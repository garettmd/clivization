"""Game setup — create a new game from configuration."""

from __future__ import annotations

import random

from clivization.data.civilizations import create_civilizations
from clivization.data.techs import build_tech_tree
from clivization.data.units import UNIT_TEMPLATES
from clivization.game.state import GameConfig, GameState
from clivization.generation.map_gen import generate_map
from clivization.models.fog import FogOfWar
from clivization.models.hex import HexCoord
from clivization.models.unit import Unit


# City name pools for AI civs
_CITY_NAMES: dict[str, list[str]] = {
    "Rome": ["Rome", "Antium", "Cumae", "Neapolis", "Ravenna", "Mediolanum"],
    "Egypt": ["Thebes", "Memphis", "Heliopolis", "Alexandria", "Pi-Ramesses"],
    "China": ["Beijing", "Shanghai", "Guangzhou", "Nanjing", "Hangzhou"],
    "Greece": ["Athens", "Sparta", "Corinth", "Argos", "Thebes"],
    "Persia": ["Persepolis", "Susa", "Pasargadae", "Ecbatana", "Sardis"],
    "Mongolia": ["Karakorum", "Sarai", "Tabriz", "Bukhara", "Samarkand"],
    "England": ["London", "York", "Nottingham", "Canterbury", "Oxford"],
    "Aztec": ["Tenochtitlan", "Texcoco", "Tlacopan", "Cholula", "Tlatelolco"],
}


def new_game(config: GameConfig, player_civ_name: str = "Rome") -> GameState:
    """Create and initialize a new game."""
    state = GameState(config=config, tech_tree=build_tech_tree())

    # Generate map
    state.game_map = generate_map(
        size=config.map_size,
        width=config.map_width,
        height=config.map_height,
        seed=config.map_seed,
    )

    # Set up civilizations
    all_civs = create_civilizations()
    rng = random.Random(config.map_seed)

    # Find player civ
    player_civ = None
    for c in all_civs:
        if c.name == player_civ_name:
            player_civ = c
            break
    if player_civ is None:
        player_civ = all_civs[0]

    player_civ.is_human = True
    state.civilizations[player_civ.id] = player_civ
    state.player_civ_id = player_civ.id
    state.fog[player_civ.id] = FogOfWar()

    # Select AI civs
    ai_candidates = [c for c in all_civs if c.name != player_civ.name]
    rng.shuffle(ai_candidates)
    ai_civs = ai_candidates[:config.num_opponents]
    for ai in ai_civs:
        state.civilizations[ai.id] = ai
        state.fog[ai.id] = FogOfWar()

    # Find starting positions (spread out on land tiles)
    all_players = [player_civ] + ai_civs
    start_positions = _find_start_positions(state, len(all_players), rng)

    # Place starting units
    for i, civ in enumerate(all_players):
        if i >= len(start_positions):
            break
        pos = start_positions[i]
        _place_starting_units(state, civ.id, pos)

    # Initial fog calculation
    for civ_id in state.civilizations:
        state.recalculate_fog(civ_id)

    return state


def _find_start_positions(
    state: GameState, count: int, rng: random.Random,
) -> list[HexCoord]:
    """Find spread-out starting positions on land tiles."""
    land = state.game_map.land_coords()
    # Filter out mountains and tiles too close to edges
    from clivization.models.terrain import Terrain
    valid = []
    for c in land:
        tile = state.game_map.get(c)
        if tile and tile.terrain not in (Terrain.MOUNTAINS, Terrain.TUNDRA, Terrain.DESERT):
            col, row = c.to_offset()
            if 3 < col < state.game_map.width - 3 and 3 < row < state.game_map.height - 3:
                valid.append(c)

    if not valid:
        valid = land

    rng.shuffle(valid)

    # Pick positions that are well-separated
    positions: list[HexCoord] = []
    min_distance = max(8, min(state.game_map.width, state.game_map.height) // (count + 1))

    for candidate in valid:
        if all(candidate.distance(p) >= min_distance for p in positions):
            positions.append(candidate)
            if len(positions) >= count:
                break

    # Fallback: just take the first N if we couldn't space them enough
    while len(positions) < count and valid:
        pos = valid.pop()
        if pos not in positions:
            positions.append(pos)

    return positions


def _place_starting_units(state: GameState, civ_id: str, position: HexCoord) -> None:
    """Place a settler and warrior at the starting position."""
    civ = state.civilizations[civ_id]

    settler_template = UNIT_TEMPLATES["settler"]
    settler = Unit(
        template_name="settler",
        owner_civ_id=civ_id,
        position=position,
        movement_remaining=float(settler_template.movement),
    )
    state.units[settler.id] = settler
    civ.unit_ids.append(settler.id)

    warrior_template = UNIT_TEMPLATES["warrior"]
    warrior = Unit(
        template_name="warrior",
        owner_civ_id=civ_id,
        position=position,
        movement_remaining=float(warrior_template.movement),
    )
    state.units[warrior.id] = warrior
    civ.unit_ids.append(warrior.id)


def get_next_city_name(state: GameState, civ_id: str) -> str:
    """Get the next unused city name for a civilization."""
    civ = state.civilizations[civ_id]
    names = _CITY_NAMES.get(civ.name, ["New City"])
    used = {state.cities[cid].name for cid in civ.city_ids if cid in state.cities}
    for name in names:
        if name not in used:
            return name
    return f"{civ.name} City {len(used) + 1}"

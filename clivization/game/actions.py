"""Player actions — movement, founding cities, combat, etc."""

from __future__ import annotations

from dataclasses import dataclass

from clivization.data.buildings import BUILDINGS
from clivization.data.units import UNIT_TEMPLATES
from clivization.game.combat import resolve_combat
from clivization.game.state import GameState, SPEED_MULTIPLIER
from clivization.models.city import City, ProductionQueue
from clivization.models.hex import HexCoord
from clivization.models.terrain import TERRAIN_DATA
from clivization.models.unit import Unit, UnitCategory


@dataclass
class ActionResult:
    success: bool
    message: str = ""


def move_unit(state: GameState, unit_id: str, target: HexCoord) -> ActionResult:
    """Move a unit to an adjacent tile."""
    unit = state.units.get(unit_id)
    if unit is None:
        return ActionResult(False, "Unit not found.")

    template = UNIT_TEMPLATES.get(unit.template_name)
    if template is None:
        return ActionResult(False, "Unknown unit type.")

    # Check adjacency
    if target not in [n for n in unit.position.neighbors()]:
        return ActionResult(False, "Target is not adjacent.")

    # Check map bounds and tile exists
    tile = state.game_map.get(target)
    if tile is None:
        return ActionResult(False, "Target is off the map.")

    terrain_info = TERRAIN_DATA[tile.terrain]

    # Check passability
    if not terrain_info.passable and template.category != UnitCategory.NAVAL:
        return ActionResult(False, f"Cannot enter {terrain_info.name}.")

    # Naval units can only go on water
    if template.category == UnitCategory.NAVAL and tile.is_land:
        return ActionResult(False, "Naval units cannot enter land.")

    # Check movement cost
    cost = float(terrain_info.movement_cost)
    if state.game_map.has_river_between(unit.position, target):
        cost += 1  # River crossing penalty

    if unit.movement_remaining < cost and unit.movement_remaining < 1:
        return ActionResult(False, "Not enough movement points.")

    # Check for enemy units (triggers combat instead)
    enemies = [u for u in state.units_at(target) if u.owner_civ_id != unit.owner_civ_id]
    if enemies:
        return attack_unit(state, unit_id, enemies[0].id)

    # Check stacking limit (1-2 loose units per tile)
    friendlies = [u for u in state.units_at(target)
                  if u.owner_civ_id == unit.owner_civ_id and u.army_id is None]
    if len(friendlies) >= 2:
        return ActionResult(False, "Tile is full (max 2 units per tile).")

    unit.position = target
    unit.movement_remaining = max(0, unit.movement_remaining - cost)
    unit.has_moved = True
    unit.fortified = False
    unit.sleeping = False

    # Update fog
    vision = template.vision
    civ = state.civilizations.get(unit.owner_civ_id)
    if civ:
        vision += civ.ability.vision_bonus
    state.fog[unit.owner_civ_id].update_vision(target, vision)

    return ActionResult(True)


def found_city(state: GameState, unit_id: str, name: str) -> ActionResult:
    """Found a city at the settler's current location."""
    unit = state.units.get(unit_id)
    if unit is None:
        return ActionResult(False, "Unit not found.")

    template = UNIT_TEMPLATES.get(unit.template_name)
    if template is None or template.category != UnitCategory.CIVILIAN:
        return ActionResult(False, "Only settlers can found cities.")

    if unit.template_name != "settler":
        return ActionResult(False, "Only settlers can found cities.")

    coord = unit.position
    tile = state.game_map.get(coord)
    if tile is None or not tile.is_land:
        return ActionResult(False, "Cannot found a city here.")

    # Check for existing city
    if state.city_at(coord) is not None:
        return ActionResult(False, "There is already a city here.")

    # Create city
    city = City(
        name=name,
        location=coord,
        owner_civ_id=unit.owner_civ_id,
    )
    # Add surrounding tiles as initial territory
    for neighbor in coord.neighbors():
        if state.game_map.in_bounds(neighbor):
            ntile = state.game_map.get(neighbor)
            if ntile and ntile.is_land and ntile.owner_civ_id is None:
                city.territory.add(neighbor)
                ntile.owner_civ_id = unit.owner_civ_id
                ntile.city_id = city.id

    tile.owner_civ_id = unit.owner_civ_id
    tile.city_id = city.id

    state.cities[city.id] = city
    civ = state.civilizations[unit.owner_civ_id]
    civ.city_ids.append(city.id)

    # Remove settler
    civ.unit_ids.remove(unit.id)
    del state.units[unit.id]

    # Update fog for the new city
    state.recalculate_fog(unit.owner_civ_id)

    return ActionResult(True, f"{name} has been founded!")


def attack_unit(state: GameState, attacker_id: str, defender_id: str) -> ActionResult:
    """Resolve combat between two units."""
    attacker = state.units.get(attacker_id)
    defender = state.units.get(defender_id)
    if attacker is None or defender is None:
        return ActionResult(False, "Unit not found.")

    atk_template = UNIT_TEMPLATES.get(attacker.template_name)
    def_template = UNIT_TEMPLATES.get(defender.template_name)
    if atk_template is None or def_template is None:
        return ActionResult(False, "Unknown unit type.")

    if attacker.has_attacked:
        return ActionResult(False, "Unit has already attacked this turn.")

    # Check range
    distance = attacker.position.distance(defender.position)
    if distance > atk_template.attack_range:
        return ActionResult(False, "Target is out of range.")

    # Determine modifiers
    def_tile = state.game_map.get(defender.position)
    across_river = state.game_map.has_river_between(attacker.position, defender.position)

    atk_civ = state.civilizations.get(attacker.owner_civ_id)
    def_civ = state.civilizations.get(defender.owner_civ_id)

    result = resolve_combat(
        attacker, atk_template,
        defender, def_template,
        defender_terrain=def_tile.terrain if def_tile else None,
        across_river=across_river,
        attacker_civ_bonus=atk_civ.ability.combat_bonus if atk_civ else 0,
        defender_civ_bonus=def_civ.ability.combat_bonus if def_civ else 0,
    )

    # Apply damage
    attacker.hp -= result.attacker_damage
    defender.hp -= result.defender_damage
    attacker.has_attacked = True

    # XP
    attacker.gain_experience(result.attacker_xp)
    defender.gain_experience(result.defender_xp)

    msg_parts = [f"Combat: {atk_template.name} vs {def_template.name}."]
    msg_parts.append(f"Attacker took {result.attacker_damage} damage, defender took {result.defender_damage} damage.")

    # Handle deaths
    if defender.hp <= 0:
        _remove_unit(state, defender)
        msg_parts.append(f"{def_template.name} destroyed!")
        # Melee attacker advances to the tile
        if atk_template.attack_range <= 1 and attacker.is_alive:
            attacker.position = defender.position
    if attacker.hp <= 0:
        _remove_unit(state, attacker)
        msg_parts.append(f"{atk_template.name} destroyed!")

    return ActionResult(True, " ".join(msg_parts))


def fortify_unit(state: GameState, unit_id: str) -> ActionResult:
    """Fortify a unit in place for defensive bonus."""
    unit = state.units.get(unit_id)
    if unit is None:
        return ActionResult(False, "Unit not found.")
    unit.fortified = True
    unit.has_moved = True  # Considered done for the turn
    return ActionResult(True, "Unit fortified.")


def sleep_unit(state: GameState, unit_id: str) -> ActionResult:
    """Put a unit to sleep until woken."""
    unit = state.units.get(unit_id)
    if unit is None:
        return ActionResult(False, "Unit not found.")
    unit.sleeping = True
    return ActionResult(True, "Unit sleeping.")


def set_city_production(
    state: GameState, city_id: str, item_type: str, item_id: str,
) -> ActionResult:
    """Set what a city is building."""
    city = state.cities.get(city_id)
    if city is None:
        return ActionResult(False, "City not found.")

    speed_mult = SPEED_MULTIPLIER[state.config.game_speed]

    if item_type == "unit":
        template = UNIT_TEMPLATES.get(item_id)
        if template is None:
            return ActionResult(False, "Unknown unit type.")
        cost = template.cost * speed_mult
    elif item_type == "building":
        building = BUILDINGS.get(item_id)
        if building is None:
            return ActionResult(False, "Unknown building.")
        if item_id in city.buildings:
            return ActionResult(False, "Already built.")
        cost = building.cost * speed_mult
    else:
        return ActionResult(False, "Invalid item type.")

    city.production_queue = ProductionQueue(
        item_type=item_type,
        item_id=item_id,
        progress=0,
        cost=cost,
    )
    return ActionResult(True)


def purchase_tile(state: GameState, city_id: str, coord: HexCoord) -> ActionResult:
    """Purchase an adjacent tile for a city using gold."""
    city = state.cities.get(city_id)
    if city is None:
        return ActionResult(False, "City not found.")

    tile = state.game_map.get(coord)
    if tile is None:
        return ActionResult(False, "Invalid tile.")

    if tile.owner_civ_id is not None:
        return ActionResult(False, "Tile is already owned.")

    # Must be adjacent to existing city territory
    adjacent = False
    for existing in city.all_tiles:
        if coord.distance(existing) == 1:
            adjacent = True
            break
    if not adjacent:
        return ActionResult(False, "Tile must be adjacent to city territory.")

    # Cost scales with number of owned tiles
    cost = 50 + len(city.territory) * 10
    civ = state.civilizations[city.owner_civ_id]
    if civ.gold < cost:
        return ActionResult(False, f"Not enough gold (need {cost}).")

    civ.gold -= cost
    city.territory.add(coord)
    tile.owner_civ_id = city.owner_civ_id
    tile.city_id = city.id

    return ActionResult(True, f"Tile purchased for {cost} gold.")


def _remove_unit(state: GameState, unit: Unit) -> None:
    """Remove a dead unit from the game state."""
    civ = state.civilizations.get(unit.owner_civ_id)
    if civ and unit.id in civ.unit_ids:
        civ.unit_ids.remove(unit.id)
    if unit.id in state.units:
        del state.units[unit.id]

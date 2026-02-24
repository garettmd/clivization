"""Central game state — ties all game systems together."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto

from clivization.data.buildings import BUILDINGS
from clivization.data.techs import build_tech_tree
from clivization.data.units import UNIT_TEMPLATES
from clivization.models.city import City
from clivization.models.civilization import Civilization
from clivization.models.fog import FogOfWar
from clivization.models.game_map import GameMap, MapSize
from clivization.models.hex import HexCoord
from clivization.models.tech import TechTree
from clivization.models.terrain import TERRAIN_DATA
from clivization.models.unit import Army, Unit


class GameSpeed(Enum):
    QUICK = auto()    # Fewer turns per era
    STANDARD = auto()
    EPIC = auto()     # More turns per era


class Difficulty(Enum):
    CHIEFTAIN = auto()   # Easy
    WARLORD = auto()
    PRINCE = auto()      # Normal (no AI bonuses)
    EMPEROR = auto()
    DEITY = auto()       # Hard


# Game speed multiplier for tech/build costs
SPEED_MULTIPLIER: dict[GameSpeed, float] = {
    GameSpeed.QUICK: 0.67,
    GameSpeed.STANDARD: 1.0,
    GameSpeed.EPIC: 1.5,
}


@dataclass
class GameConfig:
    """Configuration for a new game."""

    map_size: MapSize = MapSize.SMALL
    map_width: int | None = None
    map_height: int | None = None
    num_opponents: int = 3
    game_speed: GameSpeed = GameSpeed.STANDARD
    difficulty: Difficulty = Difficulty.PRINCE
    map_seed: int | None = None


@dataclass
class GameState:
    """The complete state of a game in progress."""

    config: GameConfig = field(default_factory=GameConfig)
    turn: int = 1
    game_map: GameMap = field(default_factory=lambda: GameMap(0, 0))
    tech_tree: TechTree = field(default_factory=build_tech_tree)

    # Entities indexed by ID
    civilizations: dict[str, Civilization] = field(default_factory=dict)
    cities: dict[str, City] = field(default_factory=dict)
    units: dict[str, Unit] = field(default_factory=dict)
    armies: dict[str, Army] = field(default_factory=dict)

    # Per-civ fog of war
    fog: dict[str, FogOfWar] = field(default_factory=dict)

    # The human player's civilization ID
    player_civ_id: str = ""

    @property
    def player_civ(self) -> Civilization:
        return self.civilizations[self.player_civ_id]

    @property
    def player_fog(self) -> FogOfWar:
        return self.fog[self.player_civ_id]

    def get_civ_cities(self, civ_id: str) -> list[City]:
        return [self.cities[cid] for cid in self.civilizations[civ_id].city_ids
                if cid in self.cities]

    def get_civ_units(self, civ_id: str) -> list[Unit]:
        return [self.units[uid] for uid in self.civilizations[civ_id].unit_ids
                if uid in self.units]

    def units_at(self, coord: HexCoord) -> list[Unit]:
        return [u for u in self.units.values() if u.position == coord and u.is_alive]

    def city_at(self, coord: HexCoord) -> City | None:
        for city in self.cities.values():
            if city.location == coord:
                return city
        return None

    def units_needing_orders(self, civ_id: str) -> list[Unit]:
        return [u for u in self.get_civ_units(civ_id) if u.needs_orders]

    def recalculate_fog(self, civ_id: str) -> None:
        """Recalculate visibility for a civilization based on units and cities."""
        fog = self.fog.get(civ_id)
        if fog is None:
            fog = FogOfWar()
            self.fog[civ_id] = fog

        fog.fog_all()

        # Vision from cities
        for city in self.get_civ_cities(civ_id):
            fog.update_vision(city.location, 2)

        # Vision from units
        for unit in self.get_civ_units(civ_id):
            template = UNIT_TEMPLATES.get(unit.template_name)
            vision = template.vision if template else 2
            fog.update_vision(unit.position, vision)

    def calculate_city_yields(self, city: City) -> dict[str, float]:
        """Calculate total yields for a city including terrain, buildings, and population."""
        yields = city.base_yields()
        civ = self.civilizations.get(city.owner_civ_id)

        # Add yields from worked tiles (city center + territory)
        for coord in city.all_tiles:
            tile = self.game_map.get(coord)
            if tile is None:
                continue
            info = TERRAIN_DATA.get(tile.terrain)
            if info:
                yields["food"] += info.food
                yields["production"] += info.production
                yields["gold"] += info.gold

            # River bonus
            if tile.has_river:
                yields["gold"] += 1

        # Add building bonuses
        for building_id in city.buildings:
            b = BUILDINGS.get(building_id)
            if b:
                yields["food"] += b.food
                yields["production"] += b.production
                yields["gold"] += b.gold
                yields["science"] += b.science
                yields["defense"] += b.defense

        # Civ ability bonuses
        if civ:
            yields["food"] *= (1 + civ.ability.food_bonus)
            yields["production"] *= (1 + civ.ability.production_bonus)
            yields["gold"] *= (1 + civ.ability.gold_bonus)
            yields["science"] *= (1 + civ.ability.science_bonus)

        return yields

"""Terrain types and their properties."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class Terrain(Enum):
    """Base terrain types for map tiles."""

    OCEAN = auto()
    COAST = auto()
    PLAINS = auto()
    GRASSLAND = auto()
    HILLS = auto()
    MOUNTAINS = auto()
    FOREST = auto()
    DESERT = auto()
    TUNDRA = auto()
    JUNGLE = auto()


@dataclass(frozen=True, slots=True)
class TerrainInfo:
    """Static properties for a terrain type."""

    name: str
    symbol: str          # Single character for map display
    color: str           # Textual CSS color name / hex
    food: int            # Base food yield
    production: int      # Base production yield
    gold: int            # Base gold yield
    movement_cost: int   # Movement points to enter
    defense_bonus: float # Multiplier (e.g., 0.25 = +25% defense)
    passable: bool       # Can land units enter?


TERRAIN_DATA: dict[Terrain, TerrainInfo] = {
    Terrain.OCEAN: TerrainInfo(
        name="Ocean", symbol="~", color="#1a3a5c",
        food=1, production=0, gold=0,
        movement_cost=1, defense_bonus=0.0, passable=False,
    ),
    Terrain.COAST: TerrainInfo(
        name="Coast", symbol="~", color="#2a6496",
        food=1, production=0, gold=1,
        movement_cost=1, defense_bonus=0.0, passable=False,
    ),
    Terrain.PLAINS: TerrainInfo(
        name="Plains", symbol=".", color="#c8b456",
        food=1, production=1, gold=0,
        movement_cost=1, defense_bonus=0.0, passable=True,
    ),
    Terrain.GRASSLAND: TerrainInfo(
        name="Grassland", symbol=",", color="#4a7c10",
        food=2, production=0, gold=0,
        movement_cost=1, defense_bonus=0.0, passable=True,
    ),
    Terrain.HILLS: TerrainInfo(
        name="Hills", symbol="^", color="#8b7355",
        food=0, production=2, gold=0,
        movement_cost=2, defense_bonus=0.25, passable=True,
    ),
    Terrain.MOUNTAINS: TerrainInfo(
        name="Mountains", symbol="▲", color="#666666",
        food=0, production=1, gold=0,
        movement_cost=99, defense_bonus=0.0, passable=False,
    ),
    Terrain.FOREST: TerrainInfo(
        name="Forest", symbol="♣", color="#2d5a1e",
        food=1, production=1, gold=0,
        movement_cost=2, defense_bonus=0.25, passable=True,
    ),
    Terrain.DESERT: TerrainInfo(
        name="Desert", symbol="░", color="#d4a844",
        food=0, production=0, gold=0,
        movement_cost=1, defense_bonus=0.0, passable=True,
    ),
    Terrain.TUNDRA: TerrainInfo(
        name="Tundra", symbol=".", color="#8fa8b8",
        food=1, production=0, gold=0,
        movement_cost=1, defense_bonus=0.0, passable=True,
    ),
    Terrain.JUNGLE: TerrainInfo(
        name="Jungle", symbol="♠", color="#1a5c1a",
        food=1, production=0, gold=0,
        movement_cost=2, defense_bonus=0.25, passable=True,
    ),
}

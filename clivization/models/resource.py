"""Strategic resources that appear on the map."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from clivization.models.terrain import Terrain


class Resource(Enum):
    """Strategic resources required for specific military units."""

    HORSES = auto()
    IRON = auto()
    COAL = auto()
    OIL = auto()
    URANIUM = auto()
    ALUMINUM = auto()


@dataclass(frozen=True, slots=True)
class ResourceInfo:
    """Static properties for a resource type."""

    name: str
    symbol: str
    color: str
    valid_terrains: frozenset[Terrain]  # Which terrain types this can spawn on


RESOURCE_DATA: dict[Resource, ResourceInfo] = {
    Resource.HORSES: ResourceInfo(
        name="Horses", symbol="🐎", color="#8b4513",
        valid_terrains=frozenset({Terrain.PLAINS, Terrain.GRASSLAND}),
    ),
    Resource.IRON: ResourceInfo(
        name="Iron", symbol="⛏", color="#708090",
        valid_terrains=frozenset({Terrain.HILLS, Terrain.PLAINS}),
    ),
    Resource.COAL: ResourceInfo(
        name="Coal", symbol="◆", color="#333333",
        valid_terrains=frozenset({Terrain.HILLS, Terrain.PLAINS, Terrain.FOREST}),
    ),
    Resource.OIL: ResourceInfo(
        name="Oil", symbol="◉", color="#1a1a1a",
        valid_terrains=frozenset({Terrain.DESERT, Terrain.PLAINS, Terrain.COAST}),
    ),
    Resource.URANIUM: ResourceInfo(
        name="Uranium", symbol="☢", color="#00ff00",
        valid_terrains=frozenset({Terrain.HILLS, Terrain.DESERT, Terrain.JUNGLE}),
    ),
    Resource.ALUMINUM: ResourceInfo(
        name="Aluminum", symbol="◈", color="#c0c0c0",
        valid_terrains=frozenset({Terrain.HILLS, Terrain.PLAINS}),
    ),
}

"""Map tile model — the state of a single hex on the game map."""

from __future__ import annotations

from dataclasses import dataclass, field

from clivization.models.hex import HexCoord, HexEdge
from clivization.models.resource import Resource
from clivization.models.terrain import Terrain


@dataclass(slots=True)
class Tile:
    """A single hex tile on the game map."""

    coord: HexCoord
    terrain: Terrain
    resource: Resource | None = None
    river_edges: frozenset[HexEdge] = field(default_factory=frozenset)

    # Ownership
    owner_civ_id: str | None = None  # Civilization that owns this tile
    city_id: str | None = None       # City this tile belongs to (if any)

    # Fog of war — per-civilization visibility is tracked in GameState,
    # but we store a cache of the last-seen turn for rendering.

    @property
    def has_river(self) -> bool:
        return len(self.river_edges) > 0

    @property
    def is_land(self) -> bool:
        return self.terrain not in (Terrain.OCEAN, Terrain.COAST)

    @property
    def is_water(self) -> bool:
        return self.terrain in (Terrain.OCEAN, Terrain.COAST)

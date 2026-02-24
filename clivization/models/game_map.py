"""Game map — a hex grid of tiles."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto

from clivization.models.hex import HexCoord, HexEdgeCoord
from clivization.models.tile import Tile


class MapSize(Enum):
    SMALL = auto()
    MEDIUM = auto()
    LARGE = auto()
    CUSTOM = auto()


# Default dimensions (width x height in hex tiles)
MAP_SIZE_DIMS: dict[MapSize, tuple[int, int]] = {
    MapSize.SMALL: (40, 25),
    MapSize.MEDIUM: (60, 38),
    MapSize.LARGE: (80, 50),
}


@dataclass
class GameMap:
    """The hex grid game map.

    Tiles are stored in a dict keyed by axial HexCoord for O(1) lookup.
    The map has a fixed rectangular extent in offset coordinates.
    """

    width: int   # columns (offset coords)
    height: int  # rows (offset coords)
    tiles: dict[HexCoord, Tile] = field(default_factory=dict)
    rivers: set[HexEdgeCoord] = field(default_factory=set)

    def __getitem__(self, coord: HexCoord) -> Tile:
        return self.tiles[coord]

    def __contains__(self, coord: HexCoord) -> bool:
        return coord in self.tiles

    def get(self, coord: HexCoord) -> Tile | None:
        return self.tiles.get(coord)

    def in_bounds(self, coord: HexCoord) -> bool:
        col, row = coord.to_offset()
        return 0 <= col < self.width and 0 <= row < self.height

    def all_coords(self) -> list[HexCoord]:
        """Return all valid coordinates in row-major order."""
        coords: list[HexCoord] = []
        for row in range(self.height):
            for col in range(self.width):
                coords.append(HexCoord.from_offset(col, row))
        return coords

    def land_coords(self) -> list[HexCoord]:
        return [c for c in self.tiles if self.tiles[c].is_land]

    def neighbors_of(self, coord: HexCoord) -> list[Tile]:
        """Return tiles for all valid neighbors of a coordinate."""
        result: list[Tile] = []
        for n in coord.neighbors():
            tile = self.tiles.get(n)
            if tile is not None:
                result.append(tile)
        return result

    def has_river_between(self, a: HexCoord, b: HexCoord) -> bool:
        edge = HexEdgeCoord.between(a, b)
        return edge is not None and edge in self.rivers

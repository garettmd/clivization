"""Fog of war tracking per civilization."""

from __future__ import annotations

from enum import IntEnum

from clivization.models.hex import HexCoord


class Visibility(IntEnum):
    """Tile visibility states for fog of war."""

    UNEXPLORED = 0  # Never seen
    FOGGED = 1      # Previously seen, shows last-known state
    VISIBLE = 2     # Currently visible (within unit/city vision range)


class FogOfWar:
    """Tracks visibility for a single civilization."""

    def __init__(self) -> None:
        self._visibility: dict[HexCoord, Visibility] = {}

    def get(self, coord: HexCoord) -> Visibility:
        return self._visibility.get(coord, Visibility.UNEXPLORED)

    def reveal(self, coord: HexCoord) -> None:
        self._visibility[coord] = Visibility.VISIBLE

    def fog_all(self) -> None:
        """Downgrade all VISIBLE tiles to FOGGED at start of turn recalculation."""
        for coord in self._visibility:
            if self._visibility[coord] == Visibility.VISIBLE:
                self._visibility[coord] = Visibility.FOGGED

    def update_vision(self, center: HexCoord, radius: int) -> None:
        """Reveal all tiles within radius of a point (unit/city vision)."""
        for coord in center.disk(radius):
            self.reveal(coord)

    @property
    def explored_coords(self) -> set[HexCoord]:
        return {c for c, v in self._visibility.items() if v >= Visibility.FOGGED}

    @property
    def visible_coords(self) -> set[HexCoord]:
        return {c for c, v in self._visibility.items() if v == Visibility.VISIBLE}

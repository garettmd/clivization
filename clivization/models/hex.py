"""Hex grid coordinate system using axial (q, r) coordinates.

We use the "offset" layout with flat-top hexagons for display, but store
coordinates in axial form for simpler math. Axial coordinates use two axes
(q, r) where the third cube coordinate s = -q - r is implicit.

Reference: https://www.redblobgames.com/grids/hexagons/
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class HexDirection(IntEnum):
    """The six directions on a hex grid (flat-top orientation)."""

    E = 0
    NE = 1
    NW = 2
    W = 3
    SW = 4
    SE = 5


# Axial direction vectors for each HexDirection
_DIRECTION_VECTORS: list[tuple[int, int]] = [
    (+1, 0),   # E
    (+1, -1),  # NE
    (0, -1),   # NW
    (-1, 0),   # W
    (-1, +1),  # SW
    (0, +1),   # SE
]


@dataclass(frozen=True, slots=True)
class HexCoord:
    """Axial hex coordinate (q, r).

    q runs east, r runs south-east. The implicit third cube coordinate
    is s = -q - r.
    """

    q: int
    r: int

    @property
    def s(self) -> int:
        return -self.q - self.r

    def neighbor(self, direction: HexDirection) -> HexCoord:
        dq, dr = _DIRECTION_VECTORS[direction]
        return HexCoord(self.q + dq, self.r + dr)

    def neighbors(self) -> list[HexCoord]:
        return [self.neighbor(d) for d in HexDirection]

    def distance(self, other: HexCoord) -> int:
        """Manhattan distance on the hex grid (cube distance)."""
        return max(
            abs(self.q - other.q),
            abs(self.r - other.r),
            abs(self.s - other.s),
        )

    def ring(self, radius: int) -> list[HexCoord]:
        """Return all hexes exactly `radius` steps away."""
        if radius == 0:
            return [self]
        results: list[HexCoord] = []
        # Start at the SW corner and walk around
        h = HexCoord(self.q - radius, self.r + radius)
        for direction in HexDirection:
            for _ in range(radius):
                results.append(h)
                h = h.neighbor(direction)
        return results

    def disk(self, radius: int) -> list[HexCoord]:
        """Return all hexes within `radius` steps (inclusive)."""
        results: list[HexCoord] = []
        for r in range(radius + 1):
            results.extend(self.ring(r))
        return results

    def to_offset(self) -> tuple[int, int]:
        """Convert axial to offset coordinates (col, row) for flat-top even-q layout."""
        col = self.q
        row = self.r + (self.q + (self.q & 1)) // 2
        return col, row

    @classmethod
    def from_offset(cls, col: int, row: int) -> HexCoord:
        """Convert offset coordinates (col, row) to axial for flat-top even-q layout."""
        q = col
        r = row - (col + (col & 1)) // 2
        return cls(q, r)

    def to_pixel(self, hex_size: float) -> tuple[float, float]:
        """Convert to pixel coordinates (center of hex) for flat-top layout."""
        x = hex_size * (3 / 2 * self.q)
        y = hex_size * (3**0.5 * (self.r + self.q / 2))
        return x, y

    def __repr__(self) -> str:
        return f"Hex({self.q}, {self.r})"


# The six edge indices for a hex (used for rivers)
class HexEdge(IntEnum):
    """Edge indices corresponding to each direction (the edge between this hex
    and the neighbor in that direction)."""

    E = 0
    NE = 1
    NW = 2
    W = 3
    SW = 4
    SE = 5


@dataclass(frozen=True, slots=True)
class HexEdgeCoord:
    """A specific edge on the hex grid, identified by the hex and direction.

    To avoid duplicates, edges are normalized so that the hex with the
    smaller coordinate (by q, then r) is the canonical holder.
    """

    hex: HexCoord
    edge: HexEdge

    @classmethod
    def between(cls, a: HexCoord, b: HexCoord) -> HexEdgeCoord | None:
        """Create the canonical edge between two adjacent hexes, or None if not adjacent."""
        for d in HexDirection:
            if a.neighbor(d) == b:
                # Normalize: use the hex with smaller (q, r)
                if (a.q, a.r) <= (b.q, b.r):
                    return cls(a, HexEdge(d))
                else:
                    opposite = HexDirection((d + 3) % 6)
                    return cls(b, HexEdge(opposite))
        return None

"""Simple value noise for map generation.

Uses a permutation-based approach for reproducible noise without
external dependencies beyond numpy.
"""

from __future__ import annotations

import numpy as np


class ValueNoise:
    """2D value noise generator with octave support."""

    def __init__(self, seed: int = 0) -> None:
        self.rng = np.random.default_rng(seed)
        self._perm = self.rng.permutation(256).astype(np.int32)

    def _hash(self, x: int, y: int) -> int:
        return int(self._perm[(self._perm[x % 256] + y) % 256])

    def _smooth(self, t: float) -> float:
        return t * t * (3 - 2 * t)

    def noise2d(self, x: float, y: float) -> float:
        """Single-octave value noise in [0, 1]."""
        x0 = int(np.floor(x))
        y0 = int(np.floor(y))
        x1 = x0 + 1
        y1 = y0 + 1

        sx = self._smooth(x - x0)
        sy = self._smooth(y - y0)

        n00 = self._hash(x0, y0) / 255.0
        n10 = self._hash(x1, y0) / 255.0
        n01 = self._hash(x0, y1) / 255.0
        n11 = self._hash(x1, y1) / 255.0

        nx0 = n00 * (1 - sx) + n10 * sx
        nx1 = n01 * (1 - sx) + n11 * sx

        return nx0 * (1 - sy) + nx1 * sy

    def octave_noise(
        self, x: float, y: float, octaves: int = 4,
        persistence: float = 0.5, lacunarity: float = 2.0,
    ) -> float:
        """Multi-octave noise with adjustable detail."""
        total = 0.0
        amplitude = 1.0
        frequency = 1.0
        max_value = 0.0

        for _ in range(octaves):
            total += self.noise2d(x * frequency, y * frequency) * amplitude
            max_value += amplitude
            amplitude *= persistence
            frequency *= lacunarity

        return total / max_value

    def noise_grid(
        self, width: int, height: int, scale: float = 0.05,
        octaves: int = 4, persistence: float = 0.5,
    ) -> np.ndarray:
        """Generate a 2D grid of noise values in [0, 1]."""
        grid = np.zeros((height, width))
        for y in range(height):
            for x in range(width):
                grid[y, x] = self.octave_noise(
                    x * scale, y * scale,
                    octaves=octaves, persistence=persistence,
                )
        return grid

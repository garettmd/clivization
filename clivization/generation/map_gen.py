"""Procedural map generation for hex grids."""

from __future__ import annotations

import random

import numpy as np

from clivization.generation.noise import ValueNoise
from clivization.models.game_map import GameMap, MapSize, MAP_SIZE_DIMS
from clivization.models.hex import HexCoord, HexEdge, HexEdgeCoord
from clivization.models.resource import Resource, RESOURCE_DATA
from clivization.models.terrain import Terrain
from clivization.models.tile import Tile


def generate_map(
    size: MapSize = MapSize.SMALL,
    width: int | None = None,
    height: int | None = None,
    seed: int | None = None,
) -> GameMap:
    """Generate a complete game map with terrain, rivers, and resources."""
    if seed is None:
        seed = random.randint(0, 2**31)

    if width is None or height is None:
        w, h = MAP_SIZE_DIMS.get(size, MAP_SIZE_DIMS[MapSize.SMALL])
        width = width or w
        height = height or h

    rng = random.Random(seed)
    noise = ValueNoise(seed)

    # Generate elevation and moisture maps
    elevation = noise.noise_grid(width, height, scale=0.06, octaves=5, persistence=0.5)
    moisture_noise = ValueNoise(seed + 1)
    moisture = moisture_noise.noise_grid(width, height, scale=0.08, octaves=4, persistence=0.5)

    # Temperature gradient (cooler at top and bottom, warmer in middle)
    temp = np.zeros((height, width))
    for y in range(height):
        lat = abs(y - height / 2) / (height / 2)  # 0 at equator, 1 at poles
        temp[y, :] = 1.0 - lat

    game_map = GameMap(width=width, height=height)

    # Assign terrain based on elevation, moisture, and temperature
    for row in range(height):
        for col in range(width):
            coord = HexCoord.from_offset(col, row)
            elev = elevation[row, col]
            moist = moisture[row, col]
            t = temp[row, col]

            terrain = _classify_terrain(elev, moist, t)
            game_map.tiles[coord] = Tile(coord=coord, terrain=terrain)

    # Apply coast adjacency
    _apply_coasts(game_map)

    # Generate rivers
    rivers = _generate_rivers(game_map, elevation, rng, count=max(3, width * height // 200))
    game_map.rivers = rivers
    _mark_river_edges(game_map, rivers)

    # Place resources
    _place_resources(game_map, rng)

    return game_map


def _classify_terrain(elevation: float, moisture: float, temperature: float) -> Terrain:
    """Determine terrain type from noise values."""
    # Deep water (~35% of map)
    if elevation < 0.48:
        return Terrain.OCEAN

    # Shallow water (coast gets applied later via adjacency, but
    # a narrow band near the water line becomes coast)
    if elevation < 0.52:
        return Terrain.COAST

    # Mountains (top ~5%)
    if elevation > 0.72:
        return Terrain.MOUNTAINS

    # Hills
    if elevation > 0.64:
        return Terrain.HILLS

    # Land biomes based on moisture and temperature
    if temperature < 0.25:
        return Terrain.TUNDRA

    if temperature > 0.70 and moisture < 0.30:
        return Terrain.DESERT

    if temperature > 0.65 and moisture > 0.60:
        return Terrain.JUNGLE

    if moisture > 0.55:
        return Terrain.FOREST

    if moisture > 0.35:
        return Terrain.GRASSLAND

    return Terrain.PLAINS


def _apply_coasts(game_map: GameMap) -> None:
    """Convert ocean tiles adjacent to land into coast."""
    to_coast: list[HexCoord] = []
    for coord, tile in game_map.tiles.items():
        if tile.terrain != Terrain.OCEAN:
            continue
        for neighbor in game_map.neighbors_of(coord):
            if neighbor.is_land:
                to_coast.append(coord)
                break
    for coord in to_coast:
        game_map.tiles[coord].terrain = Terrain.COAST


def _generate_rivers(
    game_map: GameMap,
    elevation: np.ndarray,
    rng: random.Random,
    count: int = 5,
) -> set[HexEdgeCoord]:
    """Generate rivers that flow from high elevation to low."""
    rivers: set[HexEdgeCoord] = set()

    # Find candidate start points (high elevation land tiles)
    candidates = []
    for coord, tile in game_map.tiles.items():
        if tile.terrain in (Terrain.HILLS, Terrain.MOUNTAINS):
            col, row = coord.to_offset()
            if 0 <= col < game_map.width and 0 <= row < game_map.height:
                candidates.append((coord, elevation[row, col]))

    candidates.sort(key=lambda x: x[1], reverse=True)
    starts = [c[0] for c in candidates[:count * 3]]
    rng.shuffle(starts)

    for start in starts[:count]:
        _trace_river(game_map, start, elevation, rivers, rng)

    return rivers


def _trace_river(
    game_map: GameMap,
    start: HexCoord,
    elevation: np.ndarray,
    rivers: set[HexEdgeCoord],
    rng: random.Random,
    max_length: int = 30,
) -> None:
    """Trace a single river from a starting tile downhill to water."""
    current = start
    visited: set[HexCoord] = {current}

    for _ in range(max_length):
        neighbors = [(n, game_map.tiles[n.coord] if hasattr(n, 'coord') else n)
                     for n in current.neighbors()
                     if game_map.get(n) is not None]

        if not neighbors:
            break

        # Find lowest elevation neighbor
        best_neighbor = None
        best_elev = float('inf')

        for n_coord, _ in neighbors:
            if n_coord in visited:
                continue
            nc, nr = n_coord.to_offset()
            if 0 <= nc < game_map.width and 0 <= nr < game_map.height:
                e = elevation[nr, nc]
                if e < best_elev:
                    best_elev = e
                    best_neighbor = n_coord

        if best_neighbor is None:
            break

        # Add river edge between current and best_neighbor
        edge = HexEdgeCoord.between(current, best_neighbor)
        if edge is not None:
            rivers.add(edge)

        # Stop at water
        tile = game_map.get(best_neighbor)
        if tile and tile.is_water:
            break

        visited.add(best_neighbor)
        current = best_neighbor


def _mark_river_edges(game_map: GameMap, rivers: set[HexEdgeCoord]) -> None:
    """Mark tiles that have river edges."""
    for edge in rivers:
        tile = game_map.get(edge.hex)
        if tile:
            tile.river_edges = tile.river_edges | frozenset({edge.edge})
        # Also mark the neighbor tile
        neighbor_coord = edge.hex.neighbor(edge.edge)
        neighbor = game_map.get(neighbor_coord)
        if neighbor:
            from clivization.models.hex import HexDirection
            opposite = HexEdge((edge.edge + 3) % 6)
            neighbor.river_edges = neighbor.river_edges | frozenset({opposite})


def _place_resources(game_map: GameMap, rng: random.Random) -> None:
    """Place strategic resources on valid terrain tiles."""
    land_tiles = [t for t in game_map.tiles.values() if t.is_land]

    for resource, info in RESOURCE_DATA.items():
        # Determine how many to place (roughly 1 per 50 land tiles)
        target_count = max(2, len(land_tiles) // 50)
        valid = [t for t in land_tiles
                 if t.terrain in info.valid_terrains and t.resource is None]
        rng.shuffle(valid)

        for tile in valid[:target_count]:
            tile.resource = resource

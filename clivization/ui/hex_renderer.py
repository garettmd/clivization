"""Hex map rendering for the terminal.

Renders hex tiles as ASCII art in a flat-top hex layout. Each hex is
rendered as a small character cell pattern. In the terminal, we use
a simplified representation since true hex shapes are impractical
at small scales.

Layout (flat-top, even-q offset):
  Even columns:    Odd columns (shifted down):
    / \\               / \\
   | . |             | . |
    \\ /               \\ /

In practice, each hex occupies roughly a 4-wide x 2-tall character block,
with odd columns offset by 1 row.
"""

from __future__ import annotations

from clivization.models.fog import FogOfWar, Visibility
from clivization.models.game_map import GameMap
from clivization.models.hex import HexCoord
from clivization.models.terrain import TERRAIN_DATA, Terrain
from clivization.models.unit import Unit
from clivization.models.city import City


# Character width and height of each hex cell in the terminal
HEX_CHAR_WIDTH = 5
HEX_CHAR_HEIGHT = 3

# Terrain display characters and Rich markup colors
TERRAIN_DISPLAY: dict[Terrain, tuple[str, str]] = {
    Terrain.OCEAN:     ("~~~", "rgb(26,58,92)"),
    Terrain.COAST:     ("~ ~", "rgb(42,100,150)"),
    Terrain.PLAINS:    ("...", "rgb(200,180,86)"),
    Terrain.GRASSLAND: (",,,", "rgb(74,124,16)"),
    Terrain.HILLS:     ("^^^", "rgb(139,115,85)"),
    Terrain.MOUNTAINS: ("▲▲▲", "rgb(102,102,102)"),
    Terrain.FOREST:    ("♣♣♣", "rgb(45,90,30)"),
    Terrain.DESERT:    ("░░░", "rgb(212,168,68)"),
    Terrain.TUNDRA:    ("...", "rgb(143,168,184)"),
    Terrain.JUNGLE:    ("♠♠♠", "rgb(26,92,26)"),
}

# Fog colors
FOG_COLOR = "rgb(40,40,40)"
UNEXPLORED_CHAR = "   "


def get_hex_display_position(col: int, row: int) -> tuple[int, int]:
    """Get the top-left character position for a hex at (col, row) offset coords."""
    x = col * (HEX_CHAR_WIDTH - 1)
    y = row * HEX_CHAR_HEIGHT
    if col % 2 == 1:
        y += HEX_CHAR_HEIGHT // 2  # Odd columns shift down
    return x, y


def render_tile_content(
    game_map: GameMap,
    coord: HexCoord,
    fog: FogOfWar | None,
    units: list[Unit] | None = None,
    city: City | None = None,
    is_selected: bool = False,
) -> tuple[str, str, str]:
    """Render a single tile's content as (text, fg_color, bg_color).

    Returns a 3-character string for the center of the hex, plus colors.
    """
    if fog is not None:
        vis = fog.get(coord)
        if vis == Visibility.UNEXPLORED:
            return UNEXPLORED_CHAR, "rgb(30,30,30)", "rgb(15,15,15)"

    tile = game_map.get(coord)
    if tile is None:
        return UNEXPLORED_CHAR, "rgb(30,30,30)", "rgb(15,15,15)"

    terrain_char, terrain_color = TERRAIN_DISPLAY.get(
        tile.terrain, ("???", "rgb(255,0,255)")
    )

    # Determine what to show in the center
    display = terrain_char
    fg = "rgb(200,200,200)"
    bg = terrain_color

    if fog is not None and fog.get(coord) == Visibility.FOGGED:
        # Dim the colors for fogged tiles
        bg = FOG_COLOR
        fg = "rgb(80,80,80)"

    # City takes priority
    if city is not None:
        display = f"[{city.population}]"[:3]
        fg = "rgb(255,255,255)"

    # Then units (show first unit)
    elif units:
        unit = units[0]
        from clivization.data.units import UNIT_TEMPLATES
        template = UNIT_TEMPLATES.get(unit.template_name)
        if template:
            display = template.name[:3].upper()
        fg = "rgb(255,255,100)"

    # Resource indicator
    elif tile.resource is not None and (fog is None or fog.get(coord) == Visibility.VISIBLE):
        from clivization.models.resource import RESOURCE_DATA
        info = RESOURCE_DATA.get(tile.resource)
        if info:
            display = info.name[:3].lower()
            fg = "rgb(255,200,50)"

    if is_selected:
        bg = "rgb(80,80,120)"

    return display, fg, bg

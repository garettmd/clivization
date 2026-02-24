"""Hex map widget for Textual — the main game viewport."""

from __future__ import annotations

from rich.segment import Segment
from rich.style import Style
from rich.text import Text
from textual import events
from textual.geometry import Size
from textual.message import Message
from textual.reactive import reactive
from textual.scroll_view import ScrollView
from textual.strip import Strip

from clivization.game.state import GameState
from clivization.models.hex import HexCoord
from clivization.ui.hex_renderer import (
    HEX_CHAR_HEIGHT,
    HEX_CHAR_WIDTH,
    get_hex_display_position,
    render_tile_content,
)


class MapWidget(ScrollView):
    """Scrollable hex map display widget."""

    BINDINGS = [
        ("w,up", "scroll_up_map", "Scroll Up"),
        ("s,down", "scroll_down_map", "Scroll Down"),
        ("a,left", "scroll_left_map", "Scroll Left"),
        ("d,right", "scroll_right_map", "Scroll Right"),
    ]

    cursor_col: reactive[int] = reactive(0)
    cursor_row: reactive[int] = reactive(0)

    class TileSelected(Message):
        """Fired when a tile is selected."""
        def __init__(self, coord: HexCoord) -> None:
            self.coord = coord
            super().__init__()

    class TileCursorMoved(Message):
        """Fired when cursor moves to a new tile."""
        def __init__(self, coord: HexCoord) -> None:
            self.coord = coord
            super().__init__()

    def __init__(self, game_state: GameState, **kwargs) -> None:
        super().__init__(**kwargs)
        self.game_state = game_state
        self._selected_coord: HexCoord | None = None

    @property
    def cursor_coord(self) -> HexCoord:
        return HexCoord.from_offset(self.cursor_col, self.cursor_row)

    def on_mount(self) -> None:
        # Set virtual size based on map dimensions
        gm = self.game_state.game_map
        total_w = gm.width * (HEX_CHAR_WIDTH - 1) + 2
        total_h = gm.height * HEX_CHAR_HEIGHT + 2
        self.virtual_size = Size(total_w, total_h)

        # Center on player's first unit
        civ = self.game_state.player_civ
        if civ.unit_ids:
            first_unit = self.game_state.units.get(civ.unit_ids[0])
            if first_unit:
                col, row = first_unit.position.to_offset()
                self.cursor_col = col
                self.cursor_row = row
                self._scroll_to_cursor()

    def render_line(self, y: int) -> Strip:
        """Render a single line of the map."""
        scroll_x, scroll_y = self.scroll_offset
        map_y = y + scroll_y
        width = self.size.width

        gm = self.game_state.game_map
        fog = self.game_state.fog.get(self.game_state.player_civ_id)

        segments: list[Segment] = []
        line_chars: list[tuple[str, Style]] = []

        # Pre-fill with empty
        total_w = gm.width * (HEX_CHAR_WIDTH - 1) + 2
        for _ in range(total_w):
            line_chars.append((" ", Style()))

        # Determine which hex rows could contribute to this screen line
        for col in range(gm.width):
            for row in range(gm.height):
                hx, hy = get_hex_display_position(col, row)
                # Check if this hex's rows overlap with map_y
                if not (hy <= map_y < hy + HEX_CHAR_HEIGHT):
                    continue

                coord = HexCoord.from_offset(col, row)
                is_selected = (col == self.cursor_col and row == self.cursor_row)

                units = self.game_state.units_at(coord) if fog is None or fog.get(coord).value >= 1 else []
                city = self.game_state.city_at(coord)
                # Only show units/cities the player can see
                if fog and fog.get(coord).value < 2:
                    units = []

                display, fg, bg = render_tile_content(
                    gm, coord, fog,
                    units=units if units else None,
                    city=city,
                    is_selected=is_selected,
                )

                local_y = map_y - hy
                style = Style(color=fg, bgcolor=bg)

                if local_y == 0:
                    # Top row: " / \ " pattern
                    chars = [(" ", Style(bgcolor=bg)), ("/", style),
                             (" ", style), ("\\", style), (" ", Style(bgcolor=bg))]
                elif local_y == 1:
                    # Middle row: "|xxx|" with content
                    chars = [("|", style)]
                    for ch in display[:3]:
                        chars.append((ch, style))
                    chars.append(("|", style))
                elif local_y == 2:
                    # Bottom row: " \ / "
                    chars = [(" ", Style(bgcolor=bg)), ("\\", style),
                             (" ", style), ("/", style), (" ", Style(bgcolor=bg))]
                else:
                    continue

                for i, (ch, st) in enumerate(chars):
                    pos = hx + i
                    if 0 <= pos < len(line_chars):
                        line_chars[pos] = (ch, st)

        # Convert to segments, applying scroll_x
        visible_chars = line_chars[scroll_x:scroll_x + width]
        for ch, style in visible_chars:
            segments.append(Segment(ch, style))

        # Pad if needed
        if len(segments) < width:
            segments.append(Segment(" " * (width - len(segments))))

        return Strip(segments)

    def action_scroll_up_map(self) -> None:
        self.scroll_up(3)

    def action_scroll_down_map(self) -> None:
        self.scroll_down(3)

    def action_scroll_left_map(self) -> None:
        self.scroll_left(4)

    def action_scroll_right_map(self) -> None:
        self.scroll_right(4)

    def move_cursor(self, dcol: int, drow: int) -> None:
        """Move the hex cursor."""
        gm = self.game_state.game_map
        new_col = max(0, min(self.cursor_col + dcol, gm.width - 1))
        new_row = max(0, min(self.cursor_row + drow, gm.height - 1))
        if new_col != self.cursor_col or new_row != self.cursor_row:
            self.cursor_col = new_col
            self.cursor_row = new_row
            self.post_message(self.TileCursorMoved(self.cursor_coord))
            self._scroll_to_cursor()
            self.refresh()

    def select_tile(self) -> None:
        """Select the tile under the cursor."""
        self._selected_coord = self.cursor_coord
        self.post_message(self.TileSelected(self.cursor_coord))
        self.refresh()

    def _scroll_to_cursor(self) -> None:
        """Ensure cursor hex is visible."""
        hx, hy = get_hex_display_position(self.cursor_col, self.cursor_row)
        self.scroll_to(
            hx - self.size.width // 2,
            hy - self.size.height // 2,
            animate=False,
        )

    def on_click(self, event: events.Click) -> None:
        """Handle mouse clicks on the map."""
        # Convert click position to map coordinates
        sx, sy = self.scroll_offset
        map_x = event.x + sx
        map_y = event.y + sy

        # Find which hex was clicked
        best_col, best_row = 0, 0
        best_dist = float('inf')
        gm = self.game_state.game_map

        for col in range(gm.width):
            for row in range(gm.height):
                hx, hy = get_hex_display_position(col, row)
                cx = hx + HEX_CHAR_WIDTH // 2
                cy = hy + HEX_CHAR_HEIGHT // 2
                dist = (map_x - cx) ** 2 + (map_y - cy) ** 2
                if dist < best_dist:
                    best_dist = dist
                    best_col = col
                    best_row = row

        self.cursor_col = best_col
        self.cursor_row = best_row
        self.select_tile()

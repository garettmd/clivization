"""Main game screen composing the map, info panel, and status bar."""

from __future__ import annotations

from textual import on, work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Footer, Static

from clivization.data.units import UNIT_TEMPLATES
from clivization.game.actions import (
    ActionResult,
    fortify_unit,
    found_city,
    move_unit,
    set_city_production,
    sleep_unit,
)
from clivization.game.setup import get_next_city_name
from clivization.game.state import GameState
from clivization.game.turns import process_turn
from clivization.models.hex import HexCoord
from clivization.models.unit import UnitCategory
from clivization.ui.hex_renderer import HEX_CHAR_HEIGHT, HEX_CHAR_WIDTH
from clivization.ui.info_panel import InfoPanel
from clivization.ui.map_widget import MapWidget
from clivization.ui.status_bar import StatusBar


class NotificationLog(Static):
    """Shows recent game events/notifications."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._messages: list[str] = []
        self._max = 8

    def add_message(self, msg: str) -> None:
        self._messages.append(msg)
        if len(self._messages) > self._max:
            self._messages = self._messages[-self._max:]
        self.update("\n".join(self._messages))

    def clear_messages(self) -> None:
        self._messages.clear()
        self.update("")


class GameScreen(Screen):
    """The main game screen with map, info panel, and controls."""

    BINDINGS = [
        Binding("enter,space", "select", "Select / Confirm", show=True),
        Binding("h", "cursor_left", "Move cursor left", show=False),
        Binding("j", "cursor_down", "Move cursor down", show=False),
        Binding("k", "cursor_up", "Move cursor up", show=False),
        Binding("l", "cursor_right", "Move cursor right", show=False),
        Binding("e", "end_turn", "End Turn", show=True),
        Binding("b", "found_city", "Found City", show=True),
        Binding("f", "fortify", "Fortify", show=True),
        Binding("z", "sleep", "Sleep Unit", show=True),
        Binding("n", "next_unit", "Next Unit", show=True),
        Binding("t", "tech_menu", "Tech Tree", show=True),
        Binding("c", "city_menu", "City Detail", show=True),
        Binding("q", "quit_game", "Quit", show=True),
    ]

    CSS = """
    GameScreen {
        layout: vertical;
    }
    #status-bar {
        height: 1;
        background: $accent;
        color: $text;
        padding: 0 1;
    }
    #main-area {
        height: 1fr;
    }
    #map-widget {
        width: 3fr;
    }
    #side-panel {
        width: 35;
        border-left: solid $primary;
        padding: 1;
    }
    #info-panel {
        height: 1fr;
    }
    #notification-log {
        height: 10;
        border-top: solid $primary;
        padding: 0 1;
        color: $text-muted;
    }
    Footer {
        height: 1;
    }
    """

    def __init__(self, game_state: GameState, **kwargs) -> None:
        super().__init__(**kwargs)
        self.game_state = game_state
        self._selected_unit_id: str | None = None
        self._unit_order_index: int = 0

    def compose(self) -> ComposeResult:
        yield StatusBar(self.game_state, id="status-bar")
        with Horizontal(id="main-area"):
            yield MapWidget(self.game_state, id="map-widget")
            with Vertical(id="side-panel"):
                yield InfoPanel(self.game_state, id="info-panel")
                yield NotificationLog(id="notification-log")
        yield Footer()

    def on_mount(self) -> None:
        self._refresh_all()
        self._cycle_to_next_unit()

    def _refresh_all(self) -> None:
        self.query_one(StatusBar).refresh_status()
        self.query_one(MapWidget).refresh()

    @on(MapWidget.TileCursorMoved)
    def _on_cursor_moved(self, event: MapWidget.TileCursorMoved) -> None:
        self.query_one(InfoPanel).update_tile(event.coord)

    @on(MapWidget.TileSelected)
    def _on_tile_selected(self, event: MapWidget.TileSelected) -> None:
        self.query_one(InfoPanel).update_tile(event.coord)
        self._handle_tile_interaction(event.coord)

    def _handle_tile_interaction(self, coord: HexCoord) -> None:
        """Handle selecting a tile — select units, move selected unit, etc."""
        units = self.game_state.units_at(coord)
        player_units = [u for u in units if u.owner_civ_id == self.game_state.player_civ_id]

        if self._selected_unit_id:
            selected = self.game_state.units.get(self._selected_unit_id)
            if selected and selected.position != coord:
                # Try to move selected unit to this tile
                result = move_unit(self.game_state, self._selected_unit_id, coord)
                log = self.query_one(NotificationLog)
                if result.success:
                    if result.message:
                        log.add_message(result.message)
                    self._selected_unit_id = None
                    self._refresh_all()
                    self.query_one(InfoPanel).update_tile(coord)
                    return
                else:
                    log.add_message(result.message)

        # Select a player unit on this tile
        if player_units:
            self._selected_unit_id = player_units[0].id
            log = self.query_one(NotificationLog)
            template = UNIT_TEMPLATES.get(player_units[0].template_name)
            name = template.name if template else "Unit"
            log.add_message(f"Selected: {name}")

    def action_select(self) -> None:
        map_w = self.query_one(MapWidget)
        map_w.select_tile()

    def action_cursor_left(self) -> None:
        self.query_one(MapWidget).move_cursor(-1, 0)

    def action_cursor_right(self) -> None:
        self.query_one(MapWidget).move_cursor(1, 0)

    def action_cursor_up(self) -> None:
        self.query_one(MapWidget).move_cursor(0, -1)

    def action_cursor_down(self) -> None:
        self.query_one(MapWidget).move_cursor(0, 1)

    def action_end_turn(self) -> None:
        result = process_turn(self.game_state)
        log = self.query_one(NotificationLog)
        log.clear_messages()
        for event in result.events:
            if event.civ_id == self.game_state.player_civ_id:
                log.add_message(event.message)
        log.add_message(f"--- Turn {self.game_state.turn} ---")
        self._selected_unit_id = None
        self._unit_order_index = 0
        self._refresh_all()
        self._cycle_to_next_unit()

    def action_found_city(self) -> None:
        if not self._selected_unit_id:
            return
        unit = self.game_state.units.get(self._selected_unit_id)
        if unit is None or unit.template_name != "settler":
            self.query_one(NotificationLog).add_message("Select a settler to found a city.")
            return
        name = get_next_city_name(self.game_state, unit.owner_civ_id)
        result = found_city(self.game_state, self._selected_unit_id, name)
        log = self.query_one(NotificationLog)
        if result.success:
            log.add_message(result.message)
            self._selected_unit_id = None
        else:
            log.add_message(result.message)
        self._refresh_all()

    def action_fortify(self) -> None:
        if self._selected_unit_id:
            result = fortify_unit(self.game_state, self._selected_unit_id)
            self.query_one(NotificationLog).add_message(result.message)
            self._selected_unit_id = None
            self._refresh_all()

    def action_sleep(self) -> None:
        if self._selected_unit_id:
            result = sleep_unit(self.game_state, self._selected_unit_id)
            self.query_one(NotificationLog).add_message(result.message)
            self._refresh_all()

    def action_next_unit(self) -> None:
        self._cycle_to_next_unit()

    def _cycle_to_next_unit(self) -> None:
        """Cycle to the next unit needing orders."""
        units = self.game_state.units_needing_orders(self.game_state.player_civ_id)
        if not units:
            self._selected_unit_id = None
            return

        self._unit_order_index = self._unit_order_index % len(units)
        unit = units[self._unit_order_index]
        self._selected_unit_id = unit.id
        self._unit_order_index = (self._unit_order_index + 1) % len(units)

        # Move cursor and viewport to unit
        map_w = self.query_one(MapWidget)
        col, row = unit.position.to_offset()
        map_w.cursor_col = col
        map_w.cursor_row = row
        map_w._scroll_to_cursor()
        self.query_one(InfoPanel).update_tile(unit.position)
        map_w.refresh()

        template = UNIT_TEMPLATES.get(unit.template_name)
        name = template.name if template else "Unit"
        self.query_one(NotificationLog).add_message(f"→ {name} awaiting orders")

    def action_tech_menu(self) -> None:
        from clivization.ui.tech_screen import TechScreen
        self.app.push_screen(TechScreen(self.game_state))

    def action_city_menu(self) -> None:
        # Open city detail for city at cursor
        coord = self.query_one(MapWidget).cursor_coord
        city = self.game_state.city_at(coord)
        if city and city.owner_civ_id == self.game_state.player_civ_id:
            from clivization.ui.city_screen import CityScreen
            self.app.push_screen(CityScreen(self.game_state, city.id))
        else:
            self.query_one(NotificationLog).add_message("No friendly city here.")

    def action_quit_game(self) -> None:
        self.app.exit()

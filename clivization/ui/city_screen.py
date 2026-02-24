"""City detail and production management screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Footer, Header, Static

from clivization.data.buildings import BUILDINGS
from clivization.data.units import UNIT_TEMPLATES
from clivization.game.actions import set_city_production
from clivization.game.state import GameState, SPEED_MULTIPLIER


class CityScreen(Screen):
    """Screen for managing a city: viewing stats and setting production."""

    BINDINGS = [
        Binding("escape,c", "pop_screen", "Back", show=True),
        Binding("j,down", "cursor_down", "Down", show=False),
        Binding("k,up", "cursor_up", "Up", show=False),
        Binding("enter,space", "select_item", "Build", show=True),
        Binding("tab", "toggle_category", "Toggle Units/Buildings", show=True),
    ]

    CSS = """
    CityScreen {
        background: $surface;
    }
    #city-header {
        height: 5;
        padding: 1 2;
        background: $accent;
    }
    #city-content {
        padding: 1 2;
    }
    #production-list {
        width: 1fr;
    }
    .build-item {
        padding: 0 1;
    }
    .build-item:hover {
        background: $accent-lighten-2;
    }
    .build-selected {
        background: $accent;
        padding: 0 1;
    }
    .section-header {
        background: $primary;
        padding: 0 1;
        margin-top: 1;
    }
    """

    def __init__(self, game_state: GameState, city_id: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self.game_state = game_state
        self.city_id = city_id
        self._cursor = 0
        self._show_units = True  # Toggle between units and buildings
        self._items: list[tuple[str, str, float]] = []  # (type, id, cost)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield Static(id="city-header")
        yield VerticalScroll(id="city-content")
        yield Footer()

    def on_mount(self) -> None:
        self._refresh_city_info()
        self._build_production_list()

    def _refresh_city_info(self) -> None:
        city = self.game_state.cities.get(self.city_id)
        if city is None:
            return

        yields = self.game_state.calculate_city_yields(city)
        food_surplus = yields["food"] - city.population * 2

        lines = [
            f"{city.name} - Population: {city.population}",
            f"Food: {yields['food']:.0f} (surplus: {food_surplus:+.0f}) | "
            f"Production: {yields['production']:.0f} | "
            f"Gold: {yields['gold']:.0f} | "
            f"Science: {yields['science']:.0f}",
        ]

        if not city.production_queue.is_empty:
            pq = city.production_queue
            remaining = pq.cost - pq.progress
            turns = int(remaining / max(yields["production"], 1)) + 1
            lines.append(f"Building: {pq.item_id} ({turns} turns remaining)")
        else:
            lines.append("Building: Nothing — choose production below")

        self.query_one("#city-header").update("\n".join(lines))

    def _build_production_list(self) -> None:
        city = self.game_state.cities.get(self.city_id)
        if city is None:
            return

        civ = self.game_state.player_civ
        speed_mult = SPEED_MULTIPLIER[self.game_state.config.game_speed]
        container = self.query_one("#city-content")
        container.remove_children()
        self._items.clear()

        if self._show_units:
            container.mount(Static("── UNITS ──", classes="section-header"))
            for uid, template in UNIT_TEMPLATES.items():
                # Check tech requirement
                if template.required_tech and template.required_tech not in civ.researched_techs:
                    continue
                cost = template.cost * speed_mult
                self._items.append(("unit", uid, cost))
                container.mount(Static(
                    f"  {template.name} (Str:{template.strength} Mv:{template.movement}) - Cost: {cost:.0f}",
                    classes="build-item",
                ))
        else:
            container.mount(Static("── BUILDINGS ──", classes="section-header"))
            for bid, building in BUILDINGS.items():
                if bid in city.buildings:
                    continue
                if building.required_tech and building.required_tech not in civ.researched_techs:
                    continue
                cost = building.cost * speed_mult
                self._items.append(("building", bid, cost))
                bonuses = []
                if building.food: bonuses.append(f"Food +{building.food}")
                if building.production: bonuses.append(f"Prod +{building.production}")
                if building.gold: bonuses.append(f"Gold +{building.gold}")
                if building.science: bonuses.append(f"Sci +{building.science}")
                if building.defense: bonuses.append(f"Def +{building.defense}")
                bonus_str = ", ".join(bonuses)
                container.mount(Static(
                    f"  {building.name} ({bonus_str}) - Cost: {cost:.0f}",
                    classes="build-item",
                ))

    def action_select_item(self) -> None:
        if not self._items:
            return
        idx = self._cursor % len(self._items)
        item_type, item_id, _ = self._items[idx]
        result = set_city_production(self.game_state, self.city_id, item_type, item_id)
        if result.success:
            self.app.pop_screen()

    def action_cursor_down(self) -> None:
        if self._items:
            self._cursor = (self._cursor + 1) % len(self._items)

    def action_cursor_up(self) -> None:
        if self._items:
            self._cursor = (self._cursor - 1) % len(self._items)

    def action_toggle_category(self) -> None:
        self._show_units = not self._show_units
        self._cursor = 0
        self._build_production_list()

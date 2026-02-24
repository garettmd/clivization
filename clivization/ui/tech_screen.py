"""Tech tree selection screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Footer, Header, Static

from clivization.game.state import GameState
from clivization.models.tech import ERA_ORDER, Technology


class TechItem(Static):
    """A single tech in the list."""

    def __init__(self, tech: Technology, is_researched: bool, is_current: bool, **kwargs) -> None:
        super().__init__(**kwargs)
        self.tech = tech
        self.is_researched = is_researched
        self.is_current = is_current

    def compose(self) -> ComposeResult:
        status = ""
        if self.is_researched:
            status = "[done] "
        elif self.is_current:
            status = "[>>] "

        unlocks = []
        if self.tech.unlocks_units:
            unlocks.append(f"Units: {', '.join(self.tech.unlocks_units)}")
        if self.tech.unlocks_buildings:
            unlocks.append(f"Buildings: {', '.join(self.tech.unlocks_buildings)}")
        if self.tech.unlocks_resources:
            unlocks.append(f"Resources: {', '.join(self.tech.unlocks_resources)}")

        unlock_str = (" | " + " | ".join(unlocks)) if unlocks else ""
        text = f"{status}{self.tech.name} (Cost: {self.tech.cost}){unlock_str}"

        yield Static(text)


class TechScreen(Screen):
    """Screen for viewing and selecting technologies to research."""

    BINDINGS = [
        Binding("escape,t", "pop_screen", "Back", show=True),
        Binding("enter,space", "select_tech", "Research", show=True),
        Binding("j,down", "cursor_down", "Down", show=False),
        Binding("k,up", "cursor_up", "Up", show=False),
    ]

    CSS = """
    TechScreen {
        background: $surface;
    }
    #tech-list {
        padding: 1 2;
    }
    .tech-era-header {
        background: $accent;
        color: $text;
        padding: 0 1;
        margin-top: 1;
    }
    .tech-available {
        color: $text;
        padding: 0 1;
    }
    .tech-available:hover {
        background: $accent-lighten-2;
    }
    .tech-researched {
        color: $text-muted;
        padding: 0 1;
    }
    .tech-current {
        color: $warning;
        padding: 0 1;
    }
    .tech-locked {
        color: $text-disabled;
        padding: 0 1;
    }
    """

    def __init__(self, game_state: GameState, **kwargs) -> None:
        super().__init__(**kwargs)
        self.game_state = game_state
        self._available_techs: list[Technology] = []
        self._cursor = 0

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(id="tech-list")
        yield Footer()

    def on_mount(self) -> None:
        self._build_tech_list()

    def _build_tech_list(self) -> None:
        civ = self.game_state.player_civ
        available = self.game_state.tech_tree.available_techs(civ.researched_techs)
        self._available_techs = available

        container = self.query_one("#tech-list")
        container.remove_children()

        # Current research
        if civ.current_research:
            tech = self.game_state.tech_tree.get(civ.current_research)
            if tech:
                pct = (civ.science_pool / tech.cost * 100) if tech.cost > 0 else 0
                container.mount(Static(f"Currently researching: {tech.name} ({pct:.0f}%)", classes="tech-current"))

        # List by era
        for era in ERA_ORDER:
            era_techs = self.game_state.tech_tree.techs_in_era(era)
            if not era_techs:
                continue

            container.mount(Static(f"── {era.name.upper()} ERA ──", classes="tech-era-header"))

            for tech in era_techs:
                is_researched = tech.id in civ.researched_techs
                is_current = civ.current_research == tech.id
                is_available = tech in available

                if is_researched:
                    css_class = "tech-researched"
                elif is_current:
                    css_class = "tech-current"
                elif is_available:
                    css_class = "tech-available"
                else:
                    css_class = "tech-locked"

                container.mount(TechItem(tech, is_researched, is_current, classes=css_class))

    def action_select_tech(self) -> None:
        """Select a tech to research based on cursor."""
        if not self._available_techs:
            return
        idx = self._cursor % len(self._available_techs)
        tech = self._available_techs[idx]
        civ = self.game_state.player_civ
        civ.current_research = tech.id
        civ.science_pool = 0
        self.app.pop_screen()

    def action_cursor_down(self) -> None:
        if self._available_techs:
            self._cursor = (self._cursor + 1) % len(self._available_techs)

    def action_cursor_up(self) -> None:
        if self._available_techs:
            self._cursor = (self._cursor - 1) % len(self._available_techs)

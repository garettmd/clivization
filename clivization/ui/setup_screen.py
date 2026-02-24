"""Game setup / new game screen."""

from __future__ import annotations

from textual import events
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical, Center
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label, Select, Static

from clivization.data.civilizations import create_civilizations
from clivization.game.state import Difficulty, GameConfig, GameSpeed
from clivization.models.game_map import MapSize

# Keys that navigate between fields on the setup screen
_NEXT_KEYS = {"tab", "j", "down"}
_PREV_KEYS = {"shift+tab", "k", "up"}


class SetupScreen(Screen):
    """New game setup screen."""

    BINDINGS = [
        Binding("escape", "pop_screen", "Back", show=True),
    ]

    CSS = """
    SetupScreen {
        background: $surface;
        align: center middle;
    }
    #setup-container {
        width: 60;
        height: auto;
        max-height: 80%;
        border: solid $primary;
        padding: 2 4;
    }
    .setup-label {
        margin-top: 1;
    }
    #title {
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }
    #start-btn {
        margin-top: 2;
        width: 100%;
    }
    Select {
        margin-top: 0;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Center():
            with Vertical(id="setup-container"):
                yield Static("NEW GAME", id="title")

                yield Label("Civilization:", classes="setup-label")
                civs = create_civilizations()
                yield Select(
                    [(f"{c.name} — {c.ability.name}", c.name) for c in civs],
                    id="civ-select",
                    value=civs[0].name,
                )

                yield Label("Map Size:", classes="setup-label")
                yield Select(
                    [("Small (40x25)", "small"), ("Medium (60x38)", "medium"), ("Large (80x50)", "large")],
                    id="map-size-select",
                    value="small",
                )

                yield Label("Opponents:", classes="setup-label")
                yield Select(
                    [(str(n), n) for n in range(1, 8)],
                    id="opponents-select",
                    value=3,
                )

                yield Label("Game Speed:", classes="setup-label")
                yield Select(
                    [("Quick", "quick"), ("Standard", "standard"), ("Epic", "epic")],
                    id="speed-select",
                    value="standard",
                )

                yield Label("Difficulty:", classes="setup-label")
                yield Select(
                    [
                        ("Chieftain (Easy)", "chieftain"),
                        ("Warlord", "warlord"),
                        ("Prince (Normal)", "prince"),
                        ("Emperor", "emperor"),
                        ("Deity (Hard)", "deity"),
                    ],
                    id="difficulty-select",
                    value="prince",
                )

                yield Button("Start Game", id="start-btn", variant="primary")

        yield Footer()

    def on_key(self, event: events.Key) -> None:
        """Handle keyboard navigation between fields."""
        if event.key in _NEXT_KEYS:
            self.app.action_focus_next()
            event.stop()
            event.prevent_default()
        elif event.key in _PREV_KEYS:
            self.app.action_focus_previous()
            event.stop()
            event.prevent_default()
        elif event.key == "enter":
            # If the Start button is focused, activate it; otherwise start game directly
            focused = self.app.focused
            if isinstance(focused, Button):
                focused.press()
            else:
                self.action_start_game()
            event.stop()
            event.prevent_default()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "start-btn":
            self.action_start_game()

    def action_start_game(self) -> None:
        """Gather settings and start the game."""
        civ_name = self.query_one("#civ-select", Select).value
        map_size_val = self.query_one("#map-size-select", Select).value
        opponents = self.query_one("#opponents-select", Select).value
        speed_val = self.query_one("#speed-select", Select).value
        diff_val = self.query_one("#difficulty-select", Select).value

        size_map = {"small": MapSize.SMALL, "medium": MapSize.MEDIUM, "large": MapSize.LARGE}
        speed_map = {"quick": GameSpeed.QUICK, "standard": GameSpeed.STANDARD, "epic": GameSpeed.EPIC}
        diff_map = {
            "chieftain": Difficulty.CHIEFTAIN, "warlord": Difficulty.WARLORD,
            "prince": Difficulty.PRINCE, "emperor": Difficulty.EMPEROR,
            "deity": Difficulty.DEITY,
        }

        config = GameConfig(
            map_size=size_map.get(map_size_val, MapSize.SMALL),
            num_opponents=int(opponents) if isinstance(opponents, (int, str)) else 3,
            game_speed=speed_map.get(speed_val, GameSpeed.STANDARD),
            difficulty=diff_map.get(diff_val, Difficulty.PRINCE),
        )

        from clivization.game.setup import new_game
        game_state = new_game(config, player_civ_name=str(civ_name))

        from clivization.ui.game_screen import GameScreen
        self.app.pop_screen()
        self.app.push_screen(GameScreen(game_state))

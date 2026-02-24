"""Main menu screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Center, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Static


TITLE_ART = r"""
  ██████╗██╗     ██╗██╗   ██╗██╗███████╗ █████╗ ████████╗██╗ ██████╗ ███╗   ██╗
 ██╔════╝██║     ██║██║   ██║██║╚══███╔╝██╔══██╗╚══██╔══╝██║██╔═══██╗████╗  ██║
 ██║     ██║     ██║██║   ██║██║  ███╔╝ ███████║   ██║   ██║██║   ██║██╔██╗ ██║
 ██║     ██║     ██║╚██╗ ██╔╝██║ ███╔╝  ██╔══██║   ██║   ██║██║   ██║██║╚██╗██║
 ╚██████╗███████╗██║ ╚████╔╝ ██║███████╗██║  ██║   ██║   ██║╚██████╔╝██║ ╚████║
  ╚═════╝╚══════╝╚═╝  ╚═══╝  ╚═╝╚══════╝╚═╝  ╚═╝   ╚═╝   ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
"""


class MainMenu(Screen):
    """The game's main menu."""

    BINDINGS = [
        Binding("q", "quit", "Quit", show=True),
        Binding("n", "new_game", "New Game", show=True),
    ]

    CSS = """
    MainMenu {
        background: $surface;
        align: center middle;
    }
    #menu-container {
        width: auto;
        height: auto;
        padding: 2 4;
    }
    #title-art {
        text-align: center;
        color: $accent;
        margin-bottom: 2;
    }
    #subtitle {
        text-align: center;
        color: $text-muted;
        margin-bottom: 3;
    }
    .menu-btn {
        width: 40;
        margin: 1 0;
    }
    """

    def compose(self) -> ComposeResult:
        with Center():
            with Vertical(id="menu-container"):
                yield Static(TITLE_ART, id="title-art")
                yield Static("A Terminal Strategy Game", id="subtitle")
                yield Button("New Game", id="new-game-btn", variant="primary", classes="menu-btn")
                yield Button("Quit", id="quit-btn", variant="default", classes="menu-btn")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "new-game-btn":
            self.action_new_game()
        elif event.button.id == "quit-btn":
            self.app.exit()

    def action_new_game(self) -> None:
        from clivization.ui.setup_screen import SetupScreen
        self.app.push_screen(SetupScreen())

    def action_quit(self) -> None:
        self.app.exit()

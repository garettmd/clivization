"""Main Textual application."""

from textual.app import App

from clivization.ui.main_menu import MainMenu


class ClivizationApp(App):
    """CLIvization — A Terminal Strategy Game."""

    TITLE = "CLIvization"
    CSS = """
    Screen {
        background: $surface;
    }
    """

    def on_mount(self) -> None:
        self.push_screen(MainMenu())

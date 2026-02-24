"""Entry point for CLIvization."""

from clivization.ui.app import ClivizationApp


def main() -> None:
    app = ClivizationApp()
    app.run()


if __name__ == "__main__":
    main()

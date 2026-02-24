"""Top status bar showing civ stats and turn info."""

from __future__ import annotations

from textual.widgets import Static

from clivization.game.state import GameState
from clivization.models.tech import ERA_ORDER


class StatusBar(Static):
    """Displays civilization stats at the top of the screen."""

    def __init__(self, game_state: GameState, **kwargs) -> None:
        super().__init__(**kwargs)
        self.game_state = game_state

    def refresh_status(self) -> None:
        """Update the status bar with current game state."""
        state = self.game_state
        civ = state.player_civ

        # Determine current era
        era_name = "Ancient"
        for era in reversed(ERA_ORDER):
            techs_in_era = state.tech_tree.techs_in_era(era)
            if any(t.id in civ.researched_techs for t in techs_in_era):
                era_name = era.name.capitalize()
                break

        # Research info
        research = "None"
        if civ.current_research:
            tech = state.tech_tree.get(civ.current_research)
            if tech:
                pct = (civ.science_pool / tech.cost * 100) if tech.cost > 0 else 0
                research = f"{tech.name} ({pct:.0f}%)"

        # Count units needing orders
        needs_orders = len(state.units_needing_orders(civ.id))

        parts = [
            f"Turn {state.turn}",
            f"{civ.name}",
            f"Era: {era_name}",
            f"Gold: {civ.gold}",
            f"Research: {research}",
            f"Cities: {len(civ.city_ids)}",
            f"Units: {len(civ.unit_ids)}",
        ]
        if needs_orders > 0:
            parts.append(f"Awaiting orders: {needs_orders}")

        self.update(" | ".join(parts))

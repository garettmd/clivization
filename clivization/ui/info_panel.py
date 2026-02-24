"""Side panel showing tile/unit/city information."""

from __future__ import annotations

from rich.text import Text
from textual.widgets import Static

from clivization.data.buildings import BUILDINGS
from clivization.data.units import UNIT_TEMPLATES
from clivization.game.state import GameState
from clivization.models.fog import Visibility
from clivization.models.hex import HexCoord
from clivization.models.resource import RESOURCE_DATA
from clivization.models.terrain import TERRAIN_DATA


class InfoPanel(Static):
    """Displays information about the currently selected tile."""

    def __init__(self, game_state: GameState, **kwargs) -> None:
        super().__init__(**kwargs)
        self.game_state = game_state
        self._current_coord: HexCoord | None = None

    def update_tile(self, coord: HexCoord) -> None:
        """Update the panel to show info for a tile."""
        self._current_coord = coord
        self._refresh_content()

    def _refresh_content(self) -> None:
        if self._current_coord is None:
            self.update("No tile selected")
            return

        coord = self._current_coord
        fog = self.game_state.fog.get(self.game_state.player_civ_id)

        if fog and fog.get(coord) == Visibility.UNEXPLORED:
            self.update("Unexplored")
            return

        tile = self.game_state.game_map.get(coord)
        if tile is None:
            self.update("Off map")
            return

        lines: list[str] = []
        terrain_info = TERRAIN_DATA.get(tile.terrain)
        if terrain_info:
            lines.append(f"Terrain: {terrain_info.name}")
            lines.append(f"  Food {terrain_info.food} | Prod {terrain_info.production} | Gold {terrain_info.gold}")
            if terrain_info.defense_bonus:
                lines.append(f"  Defense: +{int(terrain_info.defense_bonus * 100)}%")
            lines.append(f"  Move cost: {terrain_info.movement_cost}")

        if tile.has_river:
            lines.append("  River (+1 gold, defense bonus)")

        if tile.resource and (fog is None or fog.get(coord) == Visibility.VISIBLE):
            res_info = RESOURCE_DATA.get(tile.resource)
            if res_info:
                lines.append(f"Resource: {res_info.name}")

        col, row = coord.to_offset()
        lines.append(f"Position: ({col}, {row})")

        # City info
        city = self.game_state.city_at(coord)
        if city:
            lines.append("")
            lines.append(f"City: {city.name} (Pop {city.population})")
            yields = self.game_state.calculate_city_yields(city)
            lines.append(f"  Food: {yields['food']:.0f} | Prod: {yields['production']:.0f}")
            lines.append(f"  Gold: {yields['gold']:.0f} | Sci: {yields['science']:.0f}")
            lines.append(f"  Defense: {yields['defense']:.0f}")

            if not city.production_queue.is_empty:
                pq = city.production_queue
                pct = (pq.progress / pq.cost * 100) if pq.cost > 0 else 0
                lines.append(f"  Building: {pq.item_id} ({pct:.0f}%)")
            else:
                lines.append("  Building: Nothing")

            if city.buildings:
                lines.append(f"  Buildings: {', '.join(city.buildings)}")

        # Unit info
        if fog is None or fog.get(coord) == Visibility.VISIBLE:
            units = self.game_state.units_at(coord)
            for unit in units:
                template = UNIT_TEMPLATES.get(unit.template_name)
                if template:
                    lines.append("")
                    civ = self.game_state.civilizations.get(unit.owner_civ_id)
                    owner = civ.name if civ else "Unknown"
                    lines.append(f"Unit: {template.name} ({owner})")
                    lines.append(f"  HP: {unit.hp}/{unit.max_hp}")
                    lines.append(f"  Str: {template.strength} | Move: {unit.movement_remaining:.0f}/{template.movement}")
                    if unit.veteran_level > 0:
                        lines.append(f"  Veteran Lv{unit.veteran_level} (+{int(unit.veteran_bonus()*100)}%)")
                    if unit.fortified:
                        lines.append("  [Fortified]")

        self.update("\n".join(lines))

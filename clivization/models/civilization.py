"""Civilization model — represents a player or AI civilization."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(slots=True)
class CivAbility:
    """A unique ability that modifies gameplay for a civilization."""

    name: str
    description: str
    # Flat bonuses applied to various yields/stats
    food_bonus: float = 0.0
    production_bonus: float = 0.0
    gold_bonus: float = 0.0
    science_bonus: float = 0.0
    combat_bonus: float = 0.0
    movement_bonus: int = 0
    vision_bonus: int = 0


@dataclass(slots=True)
class Civilization:
    """A civilization in the game (player or AI)."""

    id: str = field(default_factory=lambda: uuid4().hex[:8])
    name: str = ""
    adjective: str = ""  # e.g., "Roman" for Rome
    color: str = "#ffffff"
    is_human: bool = False
    ability: CivAbility = field(default_factory=lambda: CivAbility("", ""))

    # Unique unit template name (references a UnitTemplate by name)
    unique_unit: str = ""
    unique_unit_replaces: str = ""  # Which standard unit it replaces

    # Runtime state
    gold: int = 0
    science_pool: float = 0.0  # Accumulated science toward current research
    current_research: str | None = None  # Tech ID being researched
    researched_techs: set[str] = field(default_factory=set)
    known_civs: set[str] = field(default_factory=set)  # IDs of civs we've met

    # Diplomacy
    at_war_with: set[str] = field(default_factory=set)
    open_borders_with: set[str] = field(default_factory=set)
    trade_partners: set[str] = field(default_factory=set)

    # Cities and units are tracked by ID, stored in GameState
    city_ids: list[str] = field(default_factory=list)
    unit_ids: list[str] = field(default_factory=list)

    @property
    def capital_id(self) -> str | None:
        return self.city_ids[0] if self.city_ids else None

    @property
    def is_alive(self) -> bool:
        return len(self.city_ids) > 0

    def total_science_per_turn(self, city_science: dict[str, float]) -> float:
        """Calculate total science per turn from all cities."""
        base = sum(city_science.get(cid, 0) for cid in self.city_ids)
        return base * (1 + self.ability.science_bonus)

    def total_gold_per_turn(self, city_gold: dict[str, float], unit_maintenance: float) -> float:
        """Calculate net gold per turn."""
        income = sum(city_gold.get(cid, 0) for cid in self.city_ids)
        income *= (1 + self.ability.gold_bonus)
        trade_income = len(self.trade_partners) * 3  # Base trade gold
        return income + trade_income - unit_maintenance

    def supply_cap(self, num_cities: int, total_population: int) -> int:
        """Maximum number of units before maintenance penalties spike."""
        return num_cities * 2 + total_population

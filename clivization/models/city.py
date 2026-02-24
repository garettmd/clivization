"""City model — a settled city on the map."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4

from clivization.models.hex import HexCoord


@dataclass(slots=True)
class Building:
    """A building in a city that modifies its stats."""

    id: str
    name: str
    food: int = 0
    production: int = 0
    gold: int = 0
    science: int = 0
    defense: int = 0
    required_tech: str | None = None
    cost: int = 0  # Production cost to build


@dataclass(slots=True)
class ProductionQueue:
    """What a city is currently building."""

    item_type: str = ""   # "unit" or "building"
    item_id: str = ""     # Template name/ID of what's being built
    progress: float = 0.0
    cost: float = 0.0

    @property
    def is_empty(self) -> bool:
        return self.item_type == ""

    @property
    def turns_remaining(self) -> int | None:
        """Estimated turns to complete at current production rate (set externally)."""
        remaining = self.cost - self.progress
        if remaining <= 0:
            return 0
        return None  # Caller computes based on city production


@dataclass(slots=True)
class City:
    """A city belonging to a civilization."""

    id: str = field(default_factory=lambda: uuid4().hex[:8])
    name: str = ""
    location: HexCoord = field(default_factory=lambda: HexCoord(0, 0))
    owner_civ_id: str = ""

    # Population & growth
    population: int = 1
    food_stockpile: float = 0.0

    # Owned tiles (beyond the city center)
    territory: set[HexCoord] = field(default_factory=set)

    # Buildings
    buildings: list[str] = field(default_factory=list)  # Building IDs

    # Production
    production_queue: ProductionQueue = field(default_factory=ProductionQueue)

    # Defense
    hp: int = 100
    max_hp: int = 100
    fortified: bool = False

    @property
    def all_tiles(self) -> set[HexCoord]:
        """All tiles this city works, including city center."""
        return self.territory | {self.location}

    def food_needed_for_growth(self) -> int:
        """Food surplus needed to grow to next population level."""
        return 10 + self.population * 5

    def base_yields(self) -> dict[str, float]:
        """Base yields from population alone (before buildings and tiles)."""
        return {
            "food": 2.0,  # City center always produces base food
            "production": 1.0,
            "gold": 1.0,
            "science": self.population * 1.0,
            "defense": 5.0,
        }

    def turns_to_grow(self, food_surplus: float) -> int | None:
        """Turns until next population growth at current food surplus."""
        if food_surplus <= 0:
            return None
        needed = self.food_needed_for_growth() - self.food_stockpile
        if needed <= 0:
            return 0
        return int(needed / food_surplus) + 1

    def turns_to_build(self, production_per_turn: float) -> int | None:
        """Turns until current production queue item finishes."""
        if self.production_queue.is_empty or production_per_turn <= 0:
            return None
        remaining = self.production_queue.cost - self.production_queue.progress
        if remaining <= 0:
            return 0
        return int(remaining / production_per_turn) + 1

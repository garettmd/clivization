"""Unit models — military and civilian units on the map."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from uuid import uuid4

from clivization.models.hex import HexCoord


class UnitCategory(Enum):
    """Broad unit categories for combat counters and stacking."""

    MELEE = auto()
    RANGED = auto()
    CAVALRY = auto()
    SIEGE = auto()
    NAVAL = auto()
    CIVILIAN = auto()  # Settlers, etc.


@dataclass(frozen=True, slots=True)
class UnitTemplate:
    """Static definition of a unit type."""

    name: str
    category: UnitCategory
    strength: int         # Base combat strength
    ranged_strength: int = 0  # 0 means melee only
    attack_range: int = 1     # Tiles of attack range
    movement: int = 2
    vision: int = 2
    cost: int = 40            # Production cost
    maintenance: int = 1      # Gold per turn
    required_tech: str | None = None
    required_resource: str | None = None
    era: str = "ancient"
    upgrades_to: str | None = None  # Name of the unit this upgrades to

    # Soft counter bonuses (category -> bonus multiplier)
    # e.g., {"CAVALRY": 0.3} means +30% vs cavalry
    counter_bonuses: dict[str, float] = field(default_factory=dict)


@dataclass(slots=True)
class Unit:
    """A unit instance on the map."""

    id: str = field(default_factory=lambda: uuid4().hex[:8])
    template_name: str = ""
    owner_civ_id: str = ""
    position: HexCoord = field(default_factory=lambda: HexCoord(0, 0))

    # Current state
    hp: int = 100
    max_hp: int = 100
    movement_remaining: float = 0.0
    experience: int = 0
    veteran_level: int = 0  # Each level gives small combat bonus

    # Flags
    has_moved: bool = False
    has_attacked: bool = False
    fortified: bool = False
    sleeping: bool = False

    # Army membership
    army_id: str | None = None

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    @property
    def needs_orders(self) -> bool:
        return (
            not self.has_moved
            and not self.fortified
            and not self.sleeping
            and self.is_alive
        )

    def veteran_bonus(self) -> float:
        """Combat bonus from veteran levels (5% per level, max 25%)."""
        return min(self.veteran_level * 0.05, 0.25)

    def effective_strength(self, base_strength: int) -> float:
        """Combat strength including veteran bonus and HP scaling."""
        hp_factor = self.hp / self.max_hp
        return base_strength * (1 + self.veteran_bonus()) * hp_factor

    def gain_experience(self, amount: int) -> bool:
        """Add experience and return True if a new veteran level was gained."""
        self.experience += amount
        # Level up every 10 XP, max level 5
        new_level = min(self.experience // 10, 5)
        if new_level > self.veteran_level:
            self.veteran_level = new_level
            return True
        return False

    def reset_turn(self, base_movement: int) -> None:
        """Reset per-turn state at the start of a new turn."""
        self.movement_remaining = float(base_movement)
        self.has_moved = False
        self.has_attacked = False


@dataclass(slots=True)
class Army:
    """A formal grouping of same-category units occupying one tile."""

    id: str = field(default_factory=lambda: uuid4().hex[:8])
    owner_civ_id: str = ""
    position: HexCoord = field(default_factory=lambda: HexCoord(0, 0))
    unit_ids: list[str] = field(default_factory=list)
    max_size: int = 4  # Default army cap

    @property
    def size(self) -> int:
        return len(self.unit_ids)

    @property
    def is_full(self) -> bool:
        return self.size >= self.max_size

    def army_bonus(self) -> float:
        """Combat bonus for being in an army formation.

        +10% per additional unit beyond the first.
        """
        return max(0, (self.size - 1) * 0.10)

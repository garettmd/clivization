"""Technology tree model."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto


class Era(Enum):
    """Historical eras that organize the tech tree."""

    ANCIENT = auto()
    CLASSICAL = auto()
    MEDIEVAL = auto()
    RENAISSANCE = auto()
    INDUSTRIAL = auto()
    MODERN = auto()
    FUTURE = auto()


# Number of techs needed in an era to unlock the next
ERA_ADVANCEMENT_THRESHOLD: dict[Era, int] = {
    Era.ANCIENT: 3,
    Era.CLASSICAL: 3,
    Era.MEDIEVAL: 3,
    Era.RENAISSANCE: 3,
    Era.INDUSTRIAL: 3,
    Era.MODERN: 3,
    Era.FUTURE: 0,  # Final era
}

ERA_ORDER: list[Era] = list(Era)


def next_era(era: Era) -> Era | None:
    idx = ERA_ORDER.index(era)
    if idx + 1 < len(ERA_ORDER):
        return ERA_ORDER[idx + 1]
    return None


@dataclass(frozen=True, slots=True)
class Technology:
    """A single technology in the tree."""

    id: str
    name: str
    era: Era
    cost: int  # Science points to research
    prerequisites: frozenset[str] = field(default_factory=frozenset)  # Tech IDs
    description: str = ""

    # What this tech unlocks (referenced by name/ID)
    unlocks_units: tuple[str, ...] = ()
    unlocks_buildings: tuple[str, ...] = ()
    unlocks_resources: tuple[str, ...] = ()  # Makes a resource visible/usable


@dataclass
class TechTree:
    """The complete technology tree for the game."""

    techs: dict[str, Technology] = field(default_factory=dict)

    def add(self, tech: Technology) -> None:
        self.techs[tech.id] = tech

    def get(self, tech_id: str) -> Technology | None:
        return self.techs.get(tech_id)

    def techs_in_era(self, era: Era) -> list[Technology]:
        return [t for t in self.techs.values() if t.era == era]

    def available_techs(self, researched: set[str]) -> list[Technology]:
        """Return techs that can be researched given the set of already-researched tech IDs."""
        available: list[Technology] = []
        # Determine current era access
        era_counts: dict[Era, int] = {e: 0 for e in Era}
        for tid in researched:
            tech = self.techs.get(tid)
            if tech:
                era_counts[tech.era] += 1

        max_era = Era.ANCIENT
        for era in ERA_ORDER:
            if era == Era.ANCIENT:
                continue
            prev_era = ERA_ORDER[ERA_ORDER.index(era) - 1]
            threshold = ERA_ADVANCEMENT_THRESHOLD.get(prev_era, 0)
            if era_counts.get(prev_era, 0) >= threshold:
                max_era = era
            else:
                break

        for tech in self.techs.values():
            if tech.id in researched:
                continue
            # Check era access
            if ERA_ORDER.index(tech.era) > ERA_ORDER.index(max_era):
                continue
            # Check prerequisites
            if tech.prerequisites <= researched:
                available.append(tech)

        return available

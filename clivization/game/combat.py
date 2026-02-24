"""Combat resolution system.

Design: Hybrid deterministic/stochastic. The winner is determined
deterministically by comparing effective strengths. Damage dealt has
variance (±20%) so the exact cost of a battle is unpredictable.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from clivization.models.terrain import Terrain, TERRAIN_DATA
from clivization.models.unit import Unit, UnitTemplate, Army, UnitCategory


@dataclass(frozen=True)
class CombatResult:
    """Result of a combat engagement."""

    attacker_damage: int   # Damage dealt TO attacker
    defender_damage: int   # Damage dealt TO defender
    attacker_wins: bool
    attacker_xp: int
    defender_xp: int


def compute_effective_strength(
    unit: Unit,
    template: UnitTemplate,
    terrain: Terrain | None = None,
    is_defending: bool = False,
    across_river: bool = False,
    army_bonus: float = 0.0,
    civ_combat_bonus: float = 0.0,
    counter_bonus: float = 0.0,
) -> float:
    """Calculate a unit's effective combat strength with all modifiers."""
    base = unit.effective_strength(template.strength)

    multiplier = 1.0 + army_bonus + civ_combat_bonus + counter_bonus

    if is_defending and terrain is not None:
        terrain_info = TERRAIN_DATA[terrain]
        multiplier += terrain_info.defense_bonus

    if is_defending and unit.fortified:
        multiplier += 0.25

    if not is_defending and across_river:
        multiplier -= 0.20

    return base * max(multiplier, 0.1)


def get_counter_bonus(
    attacker_template: UnitTemplate,
    defender_template: UnitTemplate,
) -> float:
    """Get the soft counter bonus for the attacker vs the defender's category."""
    return attacker_template.counter_bonuses.get(defender_template.category.name, 0.0)


def resolve_combat(
    attacker: Unit,
    attacker_template: UnitTemplate,
    defender: Unit,
    defender_template: UnitTemplate,
    defender_terrain: Terrain,
    across_river: bool = False,
    attacker_army_bonus: float = 0.0,
    defender_army_bonus: float = 0.0,
    attacker_civ_bonus: float = 0.0,
    defender_civ_bonus: float = 0.0,
) -> CombatResult:
    """Resolve combat between two units.

    The winner is determined deterministically. Damage has ±20% variance.
    """
    atk_counter = get_counter_bonus(attacker_template, defender_template)
    def_counter = get_counter_bonus(defender_template, attacker_template)

    atk_strength = compute_effective_strength(
        attacker, attacker_template,
        terrain=None, is_defending=False,
        across_river=across_river,
        army_bonus=attacker_army_bonus,
        civ_combat_bonus=attacker_civ_bonus,
        counter_bonus=atk_counter,
    )
    def_strength = compute_effective_strength(
        defender, defender_template,
        terrain=defender_terrain, is_defending=True,
        across_river=False,
        army_bonus=defender_army_bonus,
        civ_combat_bonus=defender_civ_bonus,
        counter_bonus=def_counter,
    )

    # Strength ratio determines base damage
    total = atk_strength + def_strength
    if total == 0:
        return CombatResult(0, 0, True, 0, 0)

    atk_ratio = atk_strength / total
    def_ratio = def_strength / total

    # Base damage is 30 HP scaled by the opponent's strength ratio
    base_damage = 30

    # Damage to defender (attacker's offense)
    raw_def_damage = base_damage * atk_ratio / max(def_ratio, 0.1)
    # Damage to attacker (defender's counter-attack)
    raw_atk_damage = base_damage * def_ratio / max(atk_ratio, 0.1)

    # Apply ±20% variance
    variance = 0.20
    def_damage = int(raw_def_damage * random.uniform(1 - variance, 1 + variance))
    atk_damage = int(raw_atk_damage * random.uniform(1 - variance, 1 + variance))

    # Clamp
    def_damage = max(1, min(def_damage, defender.hp))
    atk_damage = max(1, min(atk_damage, attacker.hp))

    # Winner is deterministic based on strength comparison
    attacker_wins = atk_strength >= def_strength

    # XP: winner gets more
    base_xp = 5
    if attacker_wins:
        return CombatResult(atk_damage, def_damage, True, base_xp + 3, base_xp)
    else:
        return CombatResult(atk_damage, def_damage, False, base_xp, base_xp + 3)

"""Turn processing — advance the game state when the player ends their turn."""

from __future__ import annotations

from dataclasses import dataclass, field

from clivization.data.buildings import BUILDINGS
from clivization.data.units import UNIT_TEMPLATES
from clivization.game.state import GameState, SPEED_MULTIPLIER
from clivization.models.city import City
from clivization.models.unit import Unit


@dataclass
class TurnEvent:
    """Something notable that happened during turn processing."""

    civ_id: str
    message: str
    category: str = "info"  # "info", "warning", "city", "tech", "combat"


@dataclass
class TurnResult:
    """Result of processing a turn."""

    events: list[TurnEvent] = field(default_factory=list)


def process_turn(state: GameState) -> TurnResult:
    """Process end-of-turn for all civilizations."""
    result = TurnResult()
    speed_mult = SPEED_MULTIPLIER[state.config.game_speed]

    for civ_id, civ in state.civilizations.items():
        if not civ.is_alive:
            continue

        # 1. City yields & growth
        total_science = 0.0
        total_gold = 0.0
        unit_maintenance = _calculate_maintenance(state, civ_id)

        for city in state.get_civ_cities(civ_id):
            yields = state.calculate_city_yields(city)

            # Food & growth
            food_surplus = yields["food"] - city.population * 2  # 2 food per pop consumed
            city.food_stockpile += food_surplus
            needed = city.food_needed_for_growth()

            if city.food_stockpile >= needed:
                city.population += 1
                city.food_stockpile = 0
                result.events.append(TurnEvent(
                    civ_id, f"{city.name} has grown to size {city.population}!", "city",
                ))
            elif city.food_stockpile < 0 and city.population > 1:
                city.population -= 1
                city.food_stockpile = 0
                result.events.append(TurnEvent(
                    civ_id, f"{city.name} is starving! Population decreased.", "warning",
                ))

            # Production
            if not city.production_queue.is_empty:
                city.production_queue.progress += yields["production"]
                if city.production_queue.progress >= city.production_queue.cost:
                    _complete_production(state, city, civ_id, result)

            total_science += yields["science"]
            total_gold += yields["gold"]

        # 2. Gold
        net_gold = total_gold - unit_maintenance
        trade_income = len(civ.trade_partners) * 3
        civ.gold += int(net_gold + trade_income)

        if civ.gold < 0:
            result.events.append(TurnEvent(
                civ_id, f"{civ.name} is going bankrupt!", "warning",
            ))

        # 3. Research
        if civ.current_research:
            tech = state.tech_tree.get(civ.current_research)
            if tech:
                adjusted_cost = tech.cost * speed_mult
                civ.science_pool += total_science
                if civ.science_pool >= adjusted_cost:
                    civ.researched_techs.add(tech.id)
                    civ.science_pool = 0
                    result.events.append(TurnEvent(
                        civ_id, f"{civ.name} has discovered {tech.name}!", "tech",
                    ))
                    civ.current_research = None

        # 4. Reset units for next turn
        for unit in state.get_civ_units(civ_id):
            template = UNIT_TEMPLATES.get(unit.template_name)
            if template:
                unit.reset_turn(template.movement)

        # 5. Recalculate fog
        state.recalculate_fog(civ_id)

    state.turn += 1
    return result


def _calculate_maintenance(state: GameState, civ_id: str) -> float:
    """Calculate total unit maintenance for a civilization."""
    civ = state.civilizations[civ_id]
    units = state.get_civ_units(civ_id)

    base_maintenance = 0.0
    for unit in units:
        template = UNIT_TEMPLATES.get(unit.template_name)
        if template:
            base_maintenance += template.maintenance

    # Supply cap penalty
    total_pop = sum(c.population for c in state.get_civ_cities(civ_id))
    cap = civ.supply_cap(len(civ.city_ids), total_pop)
    if len(units) > cap:
        excess = len(units) - cap
        base_maintenance += excess * 3  # Heavy penalty per unit over cap

    return base_maintenance


def _complete_production(
    state: GameState, city: City, civ_id: str, result: TurnResult,
) -> None:
    """Handle completion of a city's production queue item."""
    queue = city.production_queue
    civ = state.civilizations[civ_id]

    if queue.item_type == "unit":
        template = UNIT_TEMPLATES.get(queue.item_id)
        if template:
            unit = Unit(
                template_name=queue.item_id,
                owner_civ_id=civ_id,
                position=city.location,
                movement_remaining=float(template.movement),
            )
            state.units[unit.id] = unit
            civ.unit_ids.append(unit.id)
            result.events.append(TurnEvent(
                civ_id, f"{city.name} has trained a {template.name}!", "city",
            ))

    elif queue.item_type == "building":
        building = BUILDINGS.get(queue.item_id)
        if building and queue.item_id not in city.buildings:
            city.buildings.append(queue.item_id)
            result.events.append(TurnEvent(
                civ_id, f"{city.name} has built a {building.name}!", "city",
            ))

    # Reset queue
    queue.item_type = ""
    queue.item_id = ""
    queue.progress = 0
    queue.cost = 0

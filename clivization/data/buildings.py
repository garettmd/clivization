"""Building definitions for cities."""

from clivization.models.city import Building

BUILDINGS: dict[str, Building] = {
    # === ANCIENT ===
    "granary": Building(
        id="granary", name="Granary",
        food=2, cost=40, required_tech="agriculture",
    ),
    "mine": Building(
        id="mine", name="Mine",
        production=2, cost=40, required_tech="mining",
    ),
    "pottery_workshop": Building(
        id="pottery_workshop", name="Pottery Workshop",
        gold=1, food=1, cost=35, required_tech="pottery",
    ),

    # === CLASSICAL ===
    "library": Building(
        id="library", name="Library",
        science=3, cost=60, required_tech="mathematics",
    ),
    "walls": Building(
        id="walls", name="Walls",
        defense=15, cost=50, required_tech="construction",
    ),
    "marketplace": Building(
        id="marketplace", name="Marketplace",
        gold=3, cost=60, required_tech="currency",
    ),

    # === MEDIEVAL ===
    "university": Building(
        id="university", name="University",
        science=5, cost=100, required_tech="education",
    ),
    "bank": Building(
        id="bank", name="Bank",
        gold=5, cost=100, required_tech="banking",
    ),

    # === RENAISSANCE ===
    "stock_exchange": Building(
        id="stock_exchange", name="Stock Exchange",
        gold=8, cost=150, required_tech="economics",
    ),

    # === INDUSTRIAL ===
    "factory": Building(
        id="factory", name="Factory",
        production=5, cost=180, required_tech="industrialization",
    ),

    # === MODERN ===
    "power_plant": Building(
        id="power_plant", name="Power Plant",
        production=8, gold=2, cost=250, required_tech="electricity",
    ),
}

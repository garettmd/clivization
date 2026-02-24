"""Unit template definitions."""

from clivization.models.unit import UnitCategory, UnitTemplate

UNIT_TEMPLATES: dict[str, UnitTemplate] = {
    # === CIVILIAN ===
    "settler": UnitTemplate(
        name="Settler", category=UnitCategory.CIVILIAN,
        strength=0, movement=2, vision=2, cost=80, maintenance=0,
        era="ancient",
    ),

    # === ANCIENT ERA ===
    "warrior": UnitTemplate(
        name="Warrior", category=UnitCategory.MELEE,
        strength=8, movement=2, vision=2, cost=40, maintenance=1,
        era="ancient", upgrades_to="swordsman",
    ),
    "scout": UnitTemplate(
        name="Scout", category=UnitCategory.MELEE,
        strength=5, movement=3, vision=3, cost=25, maintenance=0,
        era="ancient",
    ),
    "archer": UnitTemplate(
        name="Archer", category=UnitCategory.RANGED,
        strength=5, ranged_strength=7, attack_range=2,
        movement=2, vision=2, cost=40, maintenance=1,
        required_tech="archery", era="ancient", upgrades_to="crossbowman",
        counter_bonuses={"MELEE": 0.0},  # No special bonus
    ),
    "spearman": UnitTemplate(
        name="Spearman", category=UnitCategory.MELEE,
        strength=10, movement=2, vision=2, cost=50, maintenance=1,
        required_tech="bronze_working", era="ancient", upgrades_to="man_at_arms",
        counter_bonuses={"CAVALRY": 0.30},  # Strong vs cavalry
    ),

    # === CLASSICAL ERA ===
    "swordsman": UnitTemplate(
        name="Swordsman", category=UnitCategory.MELEE,
        strength=14, movement=2, vision=2, cost=60, maintenance=2,
        required_tech="iron_working", required_resource="iron",
        era="classical", upgrades_to="man_at_arms",
    ),
    "horseman": UnitTemplate(
        name="Horseman", category=UnitCategory.CAVALRY,
        strength=12, movement=4, vision=2, cost=60, maintenance=2,
        required_tech="horseback_riding", required_resource="horses",
        era="classical", upgrades_to="knight",
        counter_bonuses={"RANGED": 0.30, "SIEGE": 0.30},
    ),
    "catapult": UnitTemplate(
        name="Catapult", category=UnitCategory.SIEGE,
        strength=5, ranged_strength=14, attack_range=2,
        movement=2, vision=2, cost=65, maintenance=2,
        required_tech="mathematics", era="classical", upgrades_to="cannon",
    ),
    "galley": UnitTemplate(
        name="Galley", category=UnitCategory.NAVAL,
        strength=10, movement=3, vision=2, cost=50, maintenance=1,
        era="classical", upgrades_to="caravel",
    ),

    # === MEDIEVAL ERA ===
    "man_at_arms": UnitTemplate(
        name="Man-at-Arms", category=UnitCategory.MELEE,
        strength=20, movement=2, vision=2, cost=80, maintenance=3,
        required_tech="steel", required_resource="iron",
        era="medieval", upgrades_to="musketman",
    ),
    "crossbowman": UnitTemplate(
        name="Crossbowman", category=UnitCategory.RANGED,
        strength=8, ranged_strength=16, attack_range=2,
        movement=2, vision=2, cost=80, maintenance=3,
        required_tech="machinery", era="medieval", upgrades_to="rifleman",
    ),
    "knight": UnitTemplate(
        name="Knight", category=UnitCategory.CAVALRY,
        strength=22, movement=4, vision=2, cost=90, maintenance=3,
        required_tech="chivalry", required_resource="horses",
        era="medieval", upgrades_to="cavalry",
        counter_bonuses={"RANGED": 0.30, "SIEGE": 0.30},
    ),

    # === RENAISSANCE ERA ===
    "musketman": UnitTemplate(
        name="Musketman", category=UnitCategory.MELEE,
        strength=30, movement=2, vision=2, cost=100, maintenance=4,
        required_tech="gunpowder", era="renaissance", upgrades_to="rifleman",
    ),
    "cannon": UnitTemplate(
        name="Cannon", category=UnitCategory.SIEGE,
        strength=10, ranged_strength=28, attack_range=2,
        movement=2, vision=2, cost=100, maintenance=4,
        required_tech="metallurgy", era="renaissance",
    ),
    "caravel": UnitTemplate(
        name="Caravel", category=UnitCategory.NAVAL,
        strength=20, movement=4, vision=3, cost=80, maintenance=2,
        required_tech="astronomy", era="renaissance", upgrades_to="ironclad",
    ),

    # === INDUSTRIAL ERA ===
    "rifleman": UnitTemplate(
        name="Rifleman", category=UnitCategory.RANGED,
        strength=15, ranged_strength=35, attack_range=2,
        movement=2, vision=2, cost=120, maintenance=5,
        required_tech="rifling", era="industrial", upgrades_to="infantry",
    ),
    "cavalry": UnitTemplate(
        name="Cavalry", category=UnitCategory.CAVALRY,
        strength=35, movement=5, vision=2, cost=130, maintenance=5,
        required_tech="military_science", required_resource="horses",
        era="industrial", upgrades_to="tank",
        counter_bonuses={"RANGED": 0.30, "SIEGE": 0.30},
    ),
    "ironclad": UnitTemplate(
        name="Ironclad", category=UnitCategory.NAVAL,
        strength=35, movement=4, vision=2, cost=120, maintenance=4,
        required_tech="steam_power", required_resource="coal",
        era="industrial",
    ),

    # === MODERN ERA ===
    "infantry": UnitTemplate(
        name="Infantry", category=UnitCategory.MELEE,
        strength=45, movement=2, vision=2, cost=150, maintenance=6,
        required_tech="combined_arms", era="modern",
    ),
    "tank": UnitTemplate(
        name="Tank", category=UnitCategory.CAVALRY,
        strength=50, movement=5, vision=2, cost=180, maintenance=7,
        required_tech="combined_arms", required_resource="oil",
        era="modern", upgrades_to="mech",
        counter_bonuses={"MELEE": 0.30},
    ),

    # === FUTURE ERA ===
    "mech": UnitTemplate(
        name="Mech", category=UnitCategory.CAVALRY,
        strength=65, movement=4, vision=3, cost=250, maintenance=10,
        required_tech="advanced_materials", required_resource="aluminum",
        era="future",
    ),
}

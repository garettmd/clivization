"""Technology definitions for the tech tree."""

from clivization.models.tech import Era, Technology, TechTree


def build_tech_tree() -> TechTree:
    """Construct the full tech tree."""
    tree = TechTree()

    # === ANCIENT ERA ===
    tree.add(Technology(
        id="agriculture", name="Agriculture", era=Era.ANCIENT, cost=20,
        description="Enables basic food production and city founding.",
        unlocks_buildings=("granary",),
    ))
    tree.add(Technology(
        id="mining", name="Mining", era=Era.ANCIENT, cost=20,
        description="Allows mining of hills for production.",
        unlocks_buildings=("mine",),
    ))
    tree.add(Technology(
        id="pottery", name="Pottery", era=Era.ANCIENT, cost=20,
        description="Enables food storage and early trade.",
        unlocks_buildings=("pottery_workshop",),
    ))
    tree.add(Technology(
        id="animal_husbandry", name="Animal Husbandry", era=Era.ANCIENT, cost=25,
        description="Reveals horses on the map.",
        unlocks_resources=("horses",),
        prerequisites=frozenset({"agriculture"}),
    ))
    tree.add(Technology(
        id="archery", name="Archery", era=Era.ANCIENT, cost=25,
        description="Enables ranged military units.",
        unlocks_units=("archer",),
    ))
    tree.add(Technology(
        id="bronze_working", name="Bronze Working", era=Era.ANCIENT, cost=30,
        description="Enables stronger melee units and reveals iron.",
        unlocks_units=("spearman",),
        unlocks_resources=("iron",),
        prerequisites=frozenset({"mining"}),
    ))

    # === CLASSICAL ERA ===
    tree.add(Technology(
        id="iron_working", name="Iron Working", era=Era.CLASSICAL, cost=50,
        description="Enables swordsmen and iron-based units.",
        unlocks_units=("swordsman",),
        prerequisites=frozenset({"bronze_working"}),
    ))
    tree.add(Technology(
        id="mathematics", name="Mathematics", era=Era.CLASSICAL, cost=50,
        description="Enables siege units and improves science.",
        unlocks_units=("catapult",),
        unlocks_buildings=("library",),
        prerequisites=frozenset({"archery"}),
    ))
    tree.add(Technology(
        id="horseback_riding", name="Horseback Riding", era=Era.CLASSICAL, cost=50,
        description="Enables cavalry units.",
        unlocks_units=("horseman",),
        prerequisites=frozenset({"animal_husbandry"}),
    ))
    tree.add(Technology(
        id="construction", name="Construction", era=Era.CLASSICAL, cost=55,
        description="Enables walls and defensive structures.",
        unlocks_buildings=("walls",),
        prerequisites=frozenset({"mining", "pottery"}),
    ))
    tree.add(Technology(
        id="currency", name="Currency", era=Era.CLASSICAL, cost=50,
        description="Enables marketplace and trade.",
        unlocks_buildings=("marketplace",),
        prerequisites=frozenset({"pottery"}),
    ))

    # === MEDIEVAL ERA ===
    tree.add(Technology(
        id="steel", name="Steel", era=Era.MEDIEVAL, cost=100,
        description="Stronger melee units.",
        unlocks_units=("man_at_arms",),
        prerequisites=frozenset({"iron_working"}),
    ))
    tree.add(Technology(
        id="machinery", name="Machinery", era=Era.MEDIEVAL, cost=100,
        description="Improved ranged units.",
        unlocks_units=("crossbowman",),
        prerequisites=frozenset({"mathematics", "construction"}),
    ))
    tree.add(Technology(
        id="chivalry", name="Chivalry", era=Era.MEDIEVAL, cost=110,
        description="Heavy cavalry.",
        unlocks_units=("knight",),
        prerequisites=frozenset({"horseback_riding"}),
    ))
    tree.add(Technology(
        id="education", name="Education", era=Era.MEDIEVAL, cost=100,
        description="Enables universities for more science.",
        unlocks_buildings=("university",),
        prerequisites=frozenset({"mathematics"}),
    ))
    tree.add(Technology(
        id="banking", name="Banking", era=Era.MEDIEVAL, cost=100,
        description="Enables banks for gold generation.",
        unlocks_buildings=("bank",),
        prerequisites=frozenset({"currency"}),
    ))

    # === RENAISSANCE ERA ===
    tree.add(Technology(
        id="gunpowder", name="Gunpowder", era=Era.RENAISSANCE, cost=180,
        description="Enables gunpowder units.",
        unlocks_units=("musketman",),
        prerequisites=frozenset({"steel", "machinery"}),
    ))
    tree.add(Technology(
        id="astronomy", name="Astronomy", era=Era.RENAISSANCE, cost=170,
        description="Enables ocean navigation.",
        unlocks_units=("caravel",),
        prerequisites=frozenset({"education"}),
    ))
    tree.add(Technology(
        id="economics", name="Economics", era=Era.RENAISSANCE, cost=170,
        description="Improved economic buildings.",
        unlocks_buildings=("stock_exchange",),
        prerequisites=frozenset({"banking", "education"}),
    ))
    tree.add(Technology(
        id="metallurgy", name="Metallurgy", era=Era.RENAISSANCE, cost=180,
        description="Enables cannon siege units.",
        unlocks_units=("cannon",),
        prerequisites=frozenset({"gunpowder"}),
    ))

    # === INDUSTRIAL ERA ===
    tree.add(Technology(
        id="industrialization", name="Industrialization", era=Era.INDUSTRIAL, cost=300,
        description="Enables factories and reveals coal.",
        unlocks_buildings=("factory",),
        unlocks_resources=("coal",),
        prerequisites=frozenset({"economics"}),
    ))
    tree.add(Technology(
        id="rifling", name="Rifling", era=Era.INDUSTRIAL, cost=300,
        description="Enables rifle infantry.",
        unlocks_units=("rifleman",),
        prerequisites=frozenset({"gunpowder"}),
    ))
    tree.add(Technology(
        id="military_science", name="Military Science", era=Era.INDUSTRIAL, cost=320,
        description="Enables cavalry upgrades.",
        unlocks_units=("cavalry",),
        prerequisites=frozenset({"rifling"}),
    ))
    tree.add(Technology(
        id="steam_power", name="Steam Power", era=Era.INDUSTRIAL, cost=340,
        description="Enables ironclad naval units.",
        unlocks_units=("ironclad",),
        prerequisites=frozenset({"industrialization"}),
    ))

    # === MODERN ERA ===
    tree.add(Technology(
        id="electricity", name="Electricity", era=Era.MODERN, cost=500,
        description="Enables power plant and reveals oil.",
        unlocks_buildings=("power_plant",),
        unlocks_resources=("oil",),
        prerequisites=frozenset({"industrialization"}),
    ))
    tree.add(Technology(
        id="combined_arms", name="Combined Arms", era=Era.MODERN, cost=500,
        description="Enables tanks and modern warfare.",
        unlocks_units=("tank", "infantry"),
        prerequisites=frozenset({"military_science", "electricity"}),
    ))
    tree.add(Technology(
        id="flight", name="Flight", era=Era.MODERN, cost=480,
        description="Enables air reconnaissance.",
        prerequisites=frozenset({"electricity"}),
    ))
    tree.add(Technology(
        id="nuclear_fission", name="Nuclear Fission", era=Era.MODERN, cost=600,
        description="Reveals uranium. Enables nuclear weapons.",
        unlocks_resources=("uranium",),
        prerequisites=frozenset({"combined_arms"}),
    ))

    # === FUTURE ERA ===
    tree.add(Technology(
        id="advanced_materials", name="Advanced Materials", era=Era.FUTURE, cost=800,
        description="Enables mech units. Reveals aluminum.",
        unlocks_units=("mech",),
        unlocks_resources=("aluminum",),
        prerequisites=frozenset({"nuclear_fission"}),
    ))
    tree.add(Technology(
        id="future_tech", name="Future Tech", era=Era.FUTURE, cost=1000,
        description="The culmination of scientific achievement.",
        prerequisites=frozenset({"advanced_materials"}),
    ))

    return tree

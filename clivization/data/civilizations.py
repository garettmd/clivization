"""Predefined civilizations with unique abilities and units."""

from clivization.models.civilization import Civilization, CivAbility


def create_civilizations() -> list[Civilization]:
    """Create all available civilizations for game setup."""
    return [
        Civilization(
            name="Rome", adjective="Roman", color="#8b0000",
            ability=CivAbility(
                name="Glory of Rome",
                description="All cities produce +15% production.",
                production_bonus=0.15,
            ),
            unique_unit="legion", unique_unit_replaces="swordsman",
        ),
        Civilization(
            name="Egypt", adjective="Egyptian", color="#daa520",
            ability=CivAbility(
                name="Gift of the Nile",
                description="Cities on rivers produce +2 food.",
                food_bonus=0.10,
            ),
            unique_unit="war_chariot", unique_unit_replaces="horseman",
        ),
        Civilization(
            name="China", adjective="Chinese", color="#ff4500",
            ability=CivAbility(
                name="Mandate of Heaven",
                description="+20% science output from all cities.",
                science_bonus=0.20,
            ),
            unique_unit="chu_ko_nu", unique_unit_replaces="crossbowman",
        ),
        Civilization(
            name="Greece", adjective="Greek", color="#4169e1",
            ability=CivAbility(
                name="Hellenic League",
                description="+10% combat bonus for all units.",
                combat_bonus=0.10,
            ),
            unique_unit="hoplite", unique_unit_replaces="spearman",
        ),
        Civilization(
            name="Persia", adjective="Persian", color="#800080",
            ability=CivAbility(
                name="Satrapies",
                description="+20% gold income from all sources.",
                gold_bonus=0.20,
            ),
            unique_unit="immortal", unique_unit_replaces="swordsman",
        ),
        Civilization(
            name="Mongolia", adjective="Mongolian", color="#2f4f4f",
            ability=CivAbility(
                name="Mongol Horde",
                description="All mounted units get +1 movement.",
                movement_bonus=1,
                combat_bonus=0.05,
            ),
            unique_unit="keshik", unique_unit_replaces="knight",
        ),
        Civilization(
            name="England", adjective="English", color="#dc143c",
            ability=CivAbility(
                name="Sun Never Sets",
                description="Naval units get +1 movement and +1 vision.",
                movement_bonus=1,
                vision_bonus=1,
            ),
            unique_unit="longbowman", unique_unit_replaces="crossbowman",
        ),
        Civilization(
            name="Aztec", adjective="Aztec", color="#228b22",
            ability=CivAbility(
                name="Sacrificial Captives",
                description="Combat victories yield bonus gold and culture.",
                combat_bonus=0.05,
                gold_bonus=0.10,
            ),
            unique_unit="jaguar", unique_unit_replaces="warrior",
        ),
    ]

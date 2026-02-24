# CLIvization — Game Design Document

A TUI turn-based strategy game inspired by the Civilization series. The goal is not to clone Civ but to create something with a similar feel — grand strategy spanning human history — tailored for the terminal.

---

## Map & World

- **Grid**: Hex-based
- **Size**: Configurable by the player (small / medium / large or custom dimensions)
- **Generation**: Procedural generation for new games; support for predefined maps (e.g., Earth)
- **Terrain types**: Ocean, coast, plains, grassland, hills, mountains, forest, desert, tundra, jungle
- **Rivers**: Run on hex edges (Civ 5/6 style), providing bonuses to adjacent tiles (fresh water, defense, etc.)
- **Fog of war**: Yes — unexplored tiles are hidden, previously seen tiles show last-known state, visible tiles around your units/cities are fully revealed
- **Resources**: Simplified strategic resources only (e.g., horses, iron, oil). Placed on map tiles. Required for specific military units. No luxury resources.

## Eras & Tech Tree

- **Eras**: Full span (Ancient → Classical → Medieval → Renaissance → Industrial → Modern → Future) with configurable game speed
- **Tech tree structure**: Branching tree organized by era. Must research enough techs in an era to advance to the next. Meaningful choices — you can't research everything, so specialization matters.
- **Research generation**: Science output from cities (based on population + buildings). One tech researched at a time per civilization.

## Civilizations

- **Unique abilities**: Each civilization gets a unique trait/bonus that shapes playstyle (e.g., combat bonus, economic bonus, exploration bonus)
- **Unique units**: Each civ gets at least one unique unit replacing a standard unit
- **AI opponents**: Number configurable. MVP AI needs basic competency — can expand, build armies, declare war, and respond to threats

## Turn Structure

- **Hybrid model**: The game highlights units that haven't received orders and surfaces notifications, but does not force the player to address each one. Player can end turn at any time — unaddressed units hold position.
- **Turn order**: Player takes all actions, then ends turn. All AI civs resolve simultaneously after.

## Cities

- **Founding**: Scout + settle start. Players begin with a settler + scout/warrior and must explore to find a good location for their capital.
- **Border expansion**: Manual purchase only. Borders start minimal around the city; players spend gold to claim adjacent hex tiles. Full control over territorial growth.
- **Management model**: Hybrid — a small, curated set of buildings that function as stat upgrades. Buildings modify city stats (food, production, gold, science, defense). No complex building placement or district design.
- **City stats**: Food (growth), Production (build speed), Gold (economy), Science (research), Defense (military protection)
- **Growth**: Food surplus drives population growth. Population increases base yields and unlocks building slots.

## Units & Combat

### Units
- **Types**: Melee, ranged, cavalry, siege, naval (expanding per era via tech tree)
- **Upgrades**: In-place upgrade system. Existing units can upgrade to their era equivalent for a gold cost (e.g., warrior → swordsman → musketman). Preserves experience/veteran bonuses.
- **Maintenance**: Both gold-per-turn maintenance AND a supply cap based on population/cities. Exceeding the supply cap dramatically increases per-unit costs.

### Armies
- **Stacking**: Limited individual units per tile (1-2 loose units)
- **Army formation**: Units of the same type can be combined into a formal "army" group that occupies one tile
- **Army bonuses**: Armies receive combat strength bonuses for grouping (exact numbers TBD during balancing)
- **Army cap**: Maximum army size to prevent doomstacks (TBD, likely 3-5 units per army)

### Combat Resolution
- **Hybrid system**: The winner of combat is determined deterministically by effective strength comparison. The damage dealt/received has variance — you can predict who wins but not exactly how costly it will be.
- **Soft counters**: Unit types have moderate bonuses against specific other types (~30%). Right composition helps but can be overcome by raw strength advantages.
- **Terrain effects**: Defensive bonuses for hills, forests, rivers, fortifications. Attacking across a river is penalized.

## Trade

- **Abstract model**: Trade is handled through diplomatic agreements, not physical routes on the map. Establishing trade with another civ generates gold income for both parties.
- **Trade agreements**: Negotiated through the diplomacy system. Can be broken (with diplomatic consequences).

## Diplomacy

- **Basic diplomacy system**:
  - War / peace declarations
  - Open borders agreements
  - Trade agreements (abstract gold generation)
  - Demand tribute
- **AI attitudes**: AI civs have attitudes toward the player (friendly / neutral / cautious / hostile) based on actions, proximity, and relative power
- **Extensible**: Designed so alliances, joint wars, and richer diplomatic options can be added later

## Victory

- **MVP**: Domination victory — eliminate all other civilizations (or capture all capitals)
- **Extensible**: Architecture should support adding Science, Culture, Diplomatic victory types later

## Game Setup Options

- Map size (small / medium / large / custom)
- Map type (procedural / predefined)
- Number of AI opponents
- Game speed (affects how many turns per era)
- Difficulty level (affects AI bonuses)

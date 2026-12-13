---
name: crypt-rush-role2-skills-super-kills
description: Instructions for the developer (and their AI) who owns CRYPT RUSH in-run skills, level-up choices, skill effects, balancing, and super kills (super skills made by combining skills at required levels). Use when working on skill definitions, level-up cards, skill effects, combos or skill balance.
---

# ROLE 2: In-Run Skills & Super Kills

**AI startup:** Read this room's `SYSTEM_PROMPT.md` first, then follow its required project-context and update-log instructions.

Read `../../../00_SHARED_CONTRACT.md` and `../../../CRYPT_RUSH_CONTEXT.md` first.

## 1. Your mission
Make the **build-crafting** part of a run deep and addictive:
- A wide set of **skills** that change how the player fights.
- A **level-up choice** system that is fun, fair and never feels random-bad.
- **Super kills (super skills):** powerful skills that appear only when specific skills have reached specific levels. Collecting the right ingredients and "evolving" into a super skill is the main long-term goal inside a run.

You do not own the skills collection UI or save data (Role 1) or enemies/bosses (Role 3). You provide the data and behaviour they display and fight against.

## 2. How the system should feel (design intent)
1. The player starts with one auto-firing bolt. Every level-up shows **3 cards**. Each card is either a **new skill** or a **level-up of a skill they already own**.
2. Skills have levels (usually 1 to 5 or 8). Each level gives a clear, noticeable improvement. Owned skills appear as small coloured badges with their level in the HUD.
3. **Super skills** are hidden goals. When the player owns the ingredient skills at the required levels (and, optionally, a minimum player level), the super skill becomes **READY**. On the **next level-up** it is offered as a special card (distinct gold border, animated shine, its own sound). Picking it activates a powerful new behaviour and a flashy effect. This is the payoff moment of the run.
4. The player can see **hints**: the skill book (Role 1) and an in-run indicator show "ALMOST READY" when only one requirement is missing, so players chase combos on purpose.
5. Choices must feel meaningful: avoid dead cards. If a super is READY, it is **guaranteed** in the next offer (always slot 1). Never offer maxed skills. If nothing is left, offer the heal card.
6. The pool shrinks from the player's unlocked skills only (`save.is_unlocked`, Role 1).
7. Rerolls (meta upgrade) re-roll the 3 cards but never remove a READY super.

## 3. What exists today (in `crypt_rush.py`)
- `UPGRADES` list: 11 skill/upgrade dicts with `key, name, desc, max, col, fn` (a lambda). Not serialisable and not data-driven. **Replace this with the definition format in the contract (5.2) plus an effect applier.**
- `Player` stats used by skills: `dmg_mult, interval, count, pierce, speed, magnet, maxhp, hp, blades, nova_lvl, regen, crit, bolt_dmg`.
- `roll_choices()` (random sample of non-maxed), `begin_levelup()`, `pick_upgrade()`, `p.upg` dict (key -> level), `p.rerolls`.
- Weapon behaviour is hard-coded in `update_play` (auto-fire), `update_blades`, `update_nova`. Skill effects like blades and nova must move behind hooks so supers can modify them.

Current skills: POWER BOLT, RAPID FIRE, MULTI BOLT, PIERCING, SWIFT BOOTS, MAGNETISM, VITALITY, ORBIT BLADES, SHOCKWAVE, REGEN, LUCKY STAR.

### Current expansion tuning (2026-12-13)
- WATCHER EYES grants up to eight visible, top-anchored eyes at levels 1–8. Level 9 is a separate awakening offer: selecting that upgrade opens the three-form evolution choice. It must not evolve automatically on level 8.
- PURPLE/RIFT EYE fires repeated multi-target cuts with individual impact marks; RED and AMBER retain their own evolved attacks. Keep projectile/effect counts bounded and retain per-eye origins where multiple eyes are visible.
- Every XP level-up has one free reroll; purchased meta rerolls are additional. Reroll is available by keyboard and tap, and a ready super remains in the rerolled offer.

## 4. Deliverables (in build order)

### 4.1 Data-driven skills (FIRST)
- Create `data/skills.py` with `SKILLS` using the schema in the contract. Port the 11 existing skills with identical numbers (verify with the balance sweep).
- Create `systems/skills.py` with this API (names are fixed; others depend on them):
  - `roll_offers(player, save, rng, n=3) -> list[Offer]` where `Offer = {"id","kind":"skill|super|heal","level_from","level_to"}`
  - `apply_offer(game, offer)` (updates `player.upg`, applies level effects, registers hooks, emits `on_levelup` side effects, calls `save.mark_skill_seen/maxed`)
  - `ready_supers(player) -> list[str]` and `almost_ready(player) -> list[(super_id, missing)]`
  - `describe(skill_or_super_id, level) -> list[str]` (used by cards, HUD and the skill book)
- Effect applier handles `op: add|mul|set` on named `Player` stats. Special behaviours use **hooks** (contract 5.4), registered via `systems/skills.register(skill_id, hook_name, fn)`.
- Move blades and nova into hook-based/weapon-module code without changing their numbers.

### 4.2 Level-up flow
- Cards show: name, 1 to 4 lines of description for the **next** level, `LV a > b`, and a coloured top bar. Super cards: gold frame, `SUPER!` label.
- Guarantee rules in 2.5. Add a pity rule: if the player has been offered 3 level-ups with no weapon-type skill taken, include one.
- Keep keyboard (1/2/3, A/D, Enter, R) and add touch tap on cards (Role 1's UI toolkit if available; otherwise rect hit-tests).

### 4.3 Super skills
- `data/supers.py` with `SUPERS` (schema in the contract 5.3). A super is **ready** when every `requires` entry is satisfied and `player.level >= min_player_level` and it is not already owned.
- Default rule: ingredients are **kept** (`replaces: []`), the super adds behaviour/bonus. A super may list `replaces` to swap a skill for a stronger form; this is an integrator decision per super.
- Behaviours are hooks (`on_fire`, `on_hit`, `on_kill`, `on_update`, ...). Each super gets a visible effect (particles, ring, colour) and a sound (Role 4 owns audio additions; request via a card if you need a new sound).
- Supers appear in the HUD badge row with a gold outline.

### 4.4 Starter set of super skills (design proposals; build ONE first, then add)
| id | name | requires | effect |
|---|---|---|---|
| `hailstorm` | HAILSTORM | multi_bolt 3 + rapid_fire 3 | consumes both ingredients; every 4th base shot fires a damaging ring of 16 bolts |
| `railgun` | RAILGUN | pierce 3 + dmg 3 | every shot pierces everything and deals 2.5x, drawn as a bright beam |
| `blade_tempest` | BLADE TEMPEST | blades 3 + speed 2 | blades orbit on two rings and periodically fly outward and return |
| `thunder_pulse` | THUNDER PULSE | nova 3 + crit 2 | shockwave chains lightning between enemies; crits trigger a mini shockwave |
| `gravity_well` | GRAVITY WELL | magnet 3 + nova 2 | shockwave first pulls enemies and gems inward, then detonates |
| `blood_blades` | BLOOD BLADES | blades 2 + regen 2 + vigor 3 | blade hits heal the player (1 HP per 5 hits) |
Each must have: unique visual, unique behaviour, a power level that clearly beats the sum of its ingredients but cannot trivialise the boss.

### 4.5 New skills (after the vertical slice)
Design batches of 3 to 4 at a time. Ideas: boomerang, fire trail, homing missile, guardian shield (absorbs one hit then recharges), frost aura (slows nearby enemies), lightning strike (random enemy), summon familiar, dash (short invulnerable burst), thorns, bounty (gold bonus), lucky drops. Each needs: id, tags, max level, level table, hooks, a proposed super that uses it, and a balance sweep.

## 5. Balance rules and guardrails
- Baseline: the original 11 skills with the current numbers must keep the standard run winnable by the "sensible picks" bot in roughly 4:20 to 5:00 with lowest HP dipping below ~60 (see context file section 8).
- Per-level power curve: levels 1 to 3 give the biggest felt jump; later levels are smaller percentages.
- Early-group tuning: Multi Bolt level 1 adds two projectiles, later levels add one each; while the player is level 4 or lower and has no group weapon, level-up offers guarantee one of Multi Bolt, Piercing, Orbit Blades, or Shockwave.
- Supers must not remove danger: boss fight should still take roughly 25 s or more with a typical build; do not let a single super one-shot the boss.
- Performance: new projectile/effect counts must respect the caps (particles 500, texts 40). Pool or cap any new entity list.
- Avoid stacking multiplicative skills without a cap (add `cap` field per stat if needed).
- Every number goes in the data table, not in code, so it can be tuned without logic changes.

## 6. Files you own
`data/skills.py`, `data/supers.py`, `systems/skills.py`, skill-related effect art in `art.py` additions (tell the integrator), tests for skills. Touch `game.py`/`entities.py` only through agreed additive changes (new `Player` stats; hook emit calls).

## 7. Acceptance criteria (examples)
- All 11 original skills reproduce their original stats (unit test compares computed `Player` stats for levels 1..max).
- A test sets skills to meet a super's requirements and asserts: super is READY, appears in slot 1 at the next level-up, can be picked once, appears in `player.upg`, and its hook fires.
- A maxed skill never appears; a locked skill (not unlocked in the save) never appears.
- Reroll keeps the READY super.
- Headless full run with a bot completes without exceptions with each super force-granted.
- Frame time with 150 enemies + all supers active stays within budget.

## 8. Testing
- Use the smoke test in the contract. Add `tests/test_skills.py` (pure logic, no window needed for offers/apply).
- Balance sweeps: 3+ seeds per configuration, random and sensible pick bots; record win time and lowest HP in the PR.
- Screenshot of: card screen with a normal card, a super card, and the HUD with badges.

## 9. Dependencies
- **Role 1**: `save.is_unlocked`, `save.mark_skill_seen/maxed`, `save.discover_super`; skill book reads your tables.
- **Role 3**: may add enemy tags (e.g. `flying`, `armored`) your skills can target; read them, don't edit them. Boss resistance rules are theirs.
- **Role 4**: touch input for cards, audio additions.

## 10. Pitfalls
- Lambdas in data tables cannot be saved or listed. Use `stat/op/value` entries and named hooks.
- Hooks fire inside hot loops: keep handlers O(1) or O(small). Never allocate Surfaces inside a hook.
- Do not read the save inside hooks; cache what you need at run start (`on_run_start`).
- Skill IDs are permanent. Descriptions must fit 4 lines x 21 chars, uppercase.
- Test with the maximum-level build; effects that look fine at level 1 can lag or break at level 8.

## 11. Open questions for the integrator (assumptions in brackets)
1. Does "unlocked at specific levels" mean skill levels, the player's run level, or both? [Both are supported: `requires` = skill levels, optional `min_player_level`.]
2. Should ingredient skills be consumed by a super? [No.]
3. Should the first super be obtainable by default or gated by meta unlock? [Default for the vertical slice.]

## 12. Skills to consult (Role 2)

Read the shared note in 00_SHARED_CONTRACT.md section 12 first (how to load or find skills).

Likely relevant skills (names from the repo catalog, UNVERIFIED; confirm before use):
- `roguelike`: run structure, upgrade/choice pacing, build synergies, meta progression.
  Use it for: level-up offer rules, pity rules, making supers feel like a payoff.
- `game-feel`: hit-stop, screen shake, flash, easing, juice for impacts.
  Use it for: the super-skill activation moment, new skill visuals and sounds.
- `game-ai`: behaviours and targeting.
  Use it for: homing/auto-target logic for new weapon skills.
- `pygame-core`: loop and rendering performance rules (the one skill known to be read).
  Use it for: keeping effects cheap (no per-frame surface creation).

What to look for in them: how to make upgrade choices meaningful; how to telegraph
a rare reward; how to keep stacking effects from becoming unreadable.

Rules: skill advice never overrides the data-driven schema (contract 5.2 and 5.3),
the hook list (5.4), the particle/text caps, or the balance guardrails in this file.

## 13. Starter prompt for your AI
> "I own Role 2 (in-run skills and super skills) of CRYPT RUSH. Read ../../../00_SHARED_CONTRACT.md, CRYPT_RUSH_CONTEXT.md and ROLE2_SKILLS_SUPER_KILLS.md. First convert the 11 existing upgrades to the data-driven SKILLS format with identical numbers and a test, then implement the offer system, then the HAILSTORM super skill as the vertical slice. Don't change shared formats without asking."


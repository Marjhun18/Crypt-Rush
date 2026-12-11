---
name: crypt-rush-shared-contract
description: Rules, data formats and APIs shared by all CRYPT RUSH developers. Read this BEFORE your role file. If your work changes anything in this file, stop and ask the integrator (Role 4).
---

# CRYPT RUSH: Shared Contract

You are an AI coding agent helping ONE developer who owns ONE role. Three roles build in parallel; the integrator (Role 4) merges. This file defines what everyone must agree on. Your role file says what you build.

## 0. Read first
Before changing project files, read `AI_UPDATE_LOG.md`; append a truthful dated entry for every code, content, test, documentation, or build update. Address the project owner as **Master** in direct replies.
1. `CRYPT_RUSH_CONTEXT.md` (architecture, numbers, pitfalls, testing harness). It is the source of truth for how the current game works.
2. This file.
3. Your room brief: `game/rooms/role1_onnillou_meta/ROLE1_META_PROGRESSION_MENUS.md`, `game/rooms/role2_justin_skills/ROLE2_SKILLS_SUPER_KILLS.md`, `game/rooms/role3_patrick_world/ROLE3_ENEMIES_BOSSES_MODES.md`, or `game/rooms/role4_marjhun_integration/ROLE4_INTEGRATION_DIRECTION.md`.

## 1. Game in one paragraph
CRYPT RUSH is a 16-bit survivor roguelite in Python + pygame-ce (no external assets). The player moves; the wizard auto-fires. Enemies drop XP gems; level-ups offer 3 skill cards; a boss (the Lich) appears at 4:00 and killing it wins the standard run. Gold earned each run buys permanent upgrades. Target platform is a **native mobile app** (Android first; see Role 4) as well as desktop. Internal resolution is 320x180.

## 2. Ground rules (apply to every role)
- **Python only, pygame-ce only.** No new third-party dependencies without integrator approval (mobile builds are fragile).
- **No external asset files.** Sprites, sounds and music stay procedural.
- **Text is uppercase A-Z, 0-9 and `. : ! ? + - / % ' , < > ( ) = * #` only** (custom 3x5 font). No lowercase, no accents, no emoji. Add glyphs to `_RAW_FONT` if you need more (tell Role 1 so the UI doesn't break).
- **Touch-first UI.** Anything clickable must be a rectangle at least 24x24 logical pixels (320x180 space) and work with touch/mouse AND keyboard. No hover-only features. No long text walls (max ~21 characters per line at scale 1 on a card).
- **Performance budget:** keep a frame under ~5 ms on desktop with 150 enemies (phones are several times slower). No per-frame Surface creation, no per-frame file I/O, caps on particles (500), texts (40), gems (260), enemies (150).
- **Never break the standard run.** The 4:00 Lich boss and the victory screen remain the standard-mode finale.
- **Never edit another role's files** except through a request to the integrator or an agreed interface change (section 7).
- **Save files are sacred.** Old saves must keep loading (migration). Never delete player progress.

## 3. Proposed module layout (Step 0 = integrator splits `crypt_rush.py` with ZERO behaviour change)
```
crypt_rush/
  main.py                 entry point
  constants.py  util.py   W,H, colours, clamp, fmt_time ...
  font.py  art.py  audio.py
  save.py                 [Role 1]  load/write/migrate
  ui.py  screens/         [Role 1]  widgets, title, shop, collection, settings, mode select
  data/
    skills.py             [Role 2]  SKILLS table
    supers.py             [Role 2]  SUPERS table
    meta.py               [Role 1]  META (shop) table
    enemies.py            [Role 3]  ENEMIES table
    bosses.py             [Role 3]  BOSSES table
    modes.py              [Role 3]  MODES, TWISTS, EVENTS
  systems/
    skills.py             [Role 2]  offers, apply, super check, hooks
    director.py           [Role 3]  spawning, events, twists, mode rules
    boss.py               [Role 3]  boss behaviours
    combat.py             [integrator] shared damage/knockback helpers
  entities.py             [integrator] Player, Enemy, Bolt, Gem (additive changes by owners, see 7)
  game.py                 [integrator] Game loop, state machine, update order
  input.py                [Role 4] keyboard + touch + gamepad -> actions
tests/                    everyone adds tests for their area
```
Until Step 0 is done, work inside the single file but keep your changes in clearly delimited sections, and keep functions small.

## 4. ID and naming rules
- All IDs are `lower_snake_case` strings (`"multi_bolt"`, `"hailstorm"`, `"bat_swarm"`). IDs are **permanent** once released (they live in save files). Rename = migration.
- Display names are UPPERCASE and at most 14 characters (card title width).
- Descriptions at most 4 lines x 21 characters.

## 5. Shared data formats (agree first, then build)

### 5.1 Save file (version 2) owned by Role 1
```json
{
  "version": 2,
  "gold": 0,
  "runs": 0,
  "meta": {"vigor": 0, "might": 0},
  "unlocked": {"skills": ["dmg","rate"], "supers": [], "modes": ["standard"], "characters": ["wizard"]},
  "collection": {"skills_seen": [], "skills_maxed": [], "supers_discovered": [], "enemies_seen": [], "bosses_defeated": []},
  "records": {
    "standard": {"best_time": 0.0, "best_kills": 0, "wins": 0, "fastest_win": 0.0},
    "infinity": {"best_time": 0.0, "best_kills": 0, "best_score": 0, "best_round": 0}
  },
  "settings": {"music_volume": 0.34, "sfx_volume": 1.0, "screen_shake": true, "flash": true}
}
```
Rules: unknown keys are preserved; missing keys get defaults; wrong types fall back to defaults; writes are atomic (`.tmp` + `os.replace`); `migrate(data)` upgrades older versions (v1 = the original save with `gold,best_time,best_kills,wins,runs,fastest_win,meta`). Other roles READ the save only through `save.py` helpers and WRITE only through functions Role 1 exposes (e.g. `save.mark_skill_seen(id)`, `save.record_run(mode, result)`).

### 5.2 Skill definition (Role 2 owns; Role 1 reads for the collection screen)
```python
SKILLS["multi_bolt"] = {
  "id": "multi_bolt", "name": "MULTI BOLT", "kind": "weapon",     # weapon | passive
  "tags": ["projectile"], "max_level": 4,
  "desc": ["FIRE +1 EXTRA BOLT", "EVERY SHOT"],                   # per-skill short text
  "levels": [                                                      # one entry per level, applied in order
      {"stat": "count", "op": "add", "value": 1},
  ],
  "hooks": [],                       # optional named behaviours, e.g. ["on_fire:..."] (see 5.4)
  "unlock": "default",               # default | gold:<n> | wins:<n> | mode_win:<mode> | super_only
}
```
Supported `op` values: `add`, `mul`, `set`. `stat` must be an attribute on `Player` (see context file section 5). New stats need an integrator-approved addition to `Player`.

### 5.3 Super skill definition (Role 2 owns)
```python
SUPERS["hailstorm"] = {
  "id": "hailstorm", "name": "HAILSTORM",
  "requires": {"multi_bolt": 3, "rapid_fire": 3},   # skill_id -> minimum skill level
  "min_player_level": 8,                            # optional, default 1
  "replaces": [],                                   # skill ids removed from the player when taken (usually empty)
  "hooks": ["on_fire:hailstorm_ring"],              # behaviour implemented in systems/skills.py
  "desc": ["EVERY 4TH VOLLEY", "FIRES A FULL RING"],
  "unlock": "default",
}
```

### 5.4 Gameplay hooks (the decoupling layer between skills and combat)
`Game.emit(name, **ctx)` calls every registered handler. Roles 2 and 3 register handlers; neither edits the other's code.
| hook | when | ctx |
|---|---|---|
| `on_run_start` / `on_run_end` | run begins/ends | `game` |
| `on_update` | each world update | `game, dt` |
| `on_fire` | player fires a volley | `game, target, bolts` |
| `on_hit` | player damage hits an enemy | `game, enemy, damage, crit, source` |
| `on_kill` | enemy dies | `game, enemy` |
| `on_player_hurt` | player takes damage | `game, damage` |
| `on_levelup` | player gains a level | `game, level` |
| `on_enemy_spawn` | enemy created | `game, enemy` |
| `on_boss_phase` | boss phase changes | `game, boss, phase` |
Adding a new hook name requires the integrator.

### 5.5 Enemy / boss / mode definitions (Role 3 owns)
See `ROLE3_...` section 4. Role 2 may READ `ENEMIES` tags (e.g. to target "flying" enemies) but never edit them.

## 6. Update-order contract (owned by the integrator)
`input -> player -> weapons/skills -> bolts -> enemies -> bullets -> director -> gems -> particles -> cleanup -> level-up check`. Do not reorder. If you need a new step, request it.

## 7. Changing shared things
Shared = this file, the save schema, `SKILLS`/`SUPERS` schema, hook list, `Player`/`Enemy` attribute lists, update order.
1. Open an issue titled `CONTRACT: <change>` with the exact new format and who is affected.
2. Integrator approves and ONE person (usually Role 4) makes the interface change on `main` first.
3. Feature owners then rebase and build against it.
Additive, backward-compatible changes inside your own files do not need this.

## 8. Git workflow
Branch `role<N>/<short-feature>`; one feature card per PR; no direct pushes to `main`; PR description includes: player-facing behaviour, acceptance criteria met, files touched, how you tested, screenshots (headless PNG) for any UI. Merge small playable slices often; rebase on `main` daily.

## 9. Definition of done (every card)
- [ ] Feature works in a full headless run (see `CRYPT_RUSH_CONTEXT.md` section 9) with no exceptions.
- [ ] Old save still loads; new save fields have defaults.
- [ ] Frame time still within budget with 150 enemies.
- [ ] Touch/keyboard both work for any new UI.
- [ ] Screenshots attached for visual changes.
- [ ] Balance numbers recorded in the PR (before/after).
- [ ] Context docs updated if any number or format changed.

## 10. Headless smoke test (copy into `tests/smoke.py`)
```python
import os
os.environ["SDL_VIDEODRIVER"]="dummy"; os.environ["SDL_AUDIODRIVER"]="dummy"
import pygame, random
import crypt_rush as cr
cr.SAVE_PATH="/tmp/smoke_save.json"
g=cr.Game()
g.get_move=lambda:(1,0)            # replace with a smarter bot for balance work
random.seed(1); g.new_run(start=True)
for _ in range(60*90):
    if g.state=="pause": g.set_state("play")      # dummy driver sends focus-lost
    if g.state=="levelup": g.sel=0; g.pick_upgrade(); continue
    if g.state!="play": break
    g.step(1/60.0)
print("OK", g.state, round(g.time,1))
```
Gotchas: never use `pkill -f <script>` from a shell that contains that script name; bash calls may be limited to ~300 s so run long sweeps in the background with `nohup ... &`.

## 11. Open decisions (integrator must answer; ask if blocked)
1. Infinity mode entry: (a) separate menu entry unlocked by first standard win, (b) "continue" option on the victory screen, or (c) both. Default assumption: **both**.
2. Mobile target: Android first, iOS later (assumed).
3. Super skill consumption: do supers replace their ingredient skills? Default assumption: **no** (ingredients stay, super adds an extra behaviour).

## 12. Game-dev skills library (shared note)

Source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills
It is a collection of game-development skills (about 79) with a router, covering
several engines including pygame. Each skill is a SKILL.md file with practical
guidance for an AI coding agent.

How to use it:
- If your IDE/agent supports skills, install the repo locally:
  `npx skills add gamedev-skills/awesome-gamedev-agent-skills`
  (or use your tool's own plugin/skill install command). Then the agent can load
  skills by name.
- If you cannot install it, search the web for the skill name together with
  "awesome-gamedev-agent-skills" and read the SKILL.md from a mirror. A direct
  fetch of the GitHub "blob" URL was rejected in one environment, but search
  results from these mirrors worked for `pygame-core`:
  - https://skills.sh/gamedev-skills/awesome-gamedev-agent-skills/pygame-core
  - https://claudeskills.info/skills/gamedev-skills/awesome-gamedev-agent-skills/pygame-core/
  - https://claudemarketplaces.com/skills/gamedev-skills/awesome-gamedev-agent-skills/pygame-core
- VERIFY: only `pygame-core` was read when these docs were written. Every other
  skill name in this document set is unverified. Confirm the exact name and read
  the file before following it. If a skill disagrees with this contract, THIS
  CONTRACT WINS (it matches the real code); report the conflict to the integrator.
- Skills are advice, not rules. Our constraints (Python only, pygame-ce only, no
  external assets, uppercase 3x5 font, mobile/touch, performance caps) always
  override a skill's generic suggestions.

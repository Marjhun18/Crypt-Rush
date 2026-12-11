---
name: crypt-rush-role4-integration-direction
description: Instructions for the developer (and their AI) who owns CRYPT RUSH integration, game direction, shared design docs, roadmap, builds (desktop and native mobile), input/touch, performance and playtest notes. Use when merging features, planning the roadmap, resolving cross-role conflicts, building the app, or running playtests.
---

# ROLE 4: Integration & Game Direction

**AI startup:** Read this room's `SYSTEM_PROMPT.md` first, then follow its required project-context and update-log instructions.

Read `../../../00_SHARED_CONTRACT.md` and `../../../CRYPT_RUSH_CONTEXT.md` first. Roles 1 to 3 build features; you keep them compatible, playable, and shipped.

## 1. Your mission
- **Shared design docs:** keep the single source of truth for rules, formats and decisions.
- **Integration:** merge features into a playable `main` and keep it playable every day.
- **Builds:** desktop builds and the **native mobile app** (Android first).
- **Playtest notes:** collect, organise and turn feedback into cards.
- **Roadmap and direction:** decide order and scope; protect the game's feel.

You are the tie-breaker between roles, the owner of the shared contract, and the last reviewer before anything reaches `main`.

## 2. Current state (from `CRYPT_RUSH_CONTEXT.md`)
- One file, `crypt_rush.py`, pygame-ce only, 320x180 internal resolution, fully procedural art/audio.
- Complete loop works (title, run, level-ups, events, Lich boss, victory/death, gold, shop). Tested only with headless bots.
- **Never verified:** audio by ear, real display (SCALED/vsync/fullscreen), human playtest, any mobile device.
- Keyboard-only input. Save path is script-relative. Pure-Python music generation at start-up (about 0.2 s on desktop).

## 3. Deliverables (in build order)

### 3.1 Step 0: module split (before anyone branches)
Split `crypt_rush.py` into the layout in the contract (section 3) with **zero behaviour change**.
- Method: move code in small commits; after each commit run the smoke test and compare a seeded headless run (same `random.seed`, same bot) - the end result (`time`, `kills`, `level`) should be identical to the single-file version.
- Freeze feature work on all roles until this lands. Tag the commit `v0.1-split`.
- Create `tests/smoke.py` (contract section 10), a screenshot script (960x540 PNGs of title, shop, play, level-up, boss, results), and a bot sweep script (see context file section 9). These run in CI.

### 3.2 Repository and process setup
- `main` protected; PRs required; small PRs; squash merge; conventional titles (`role2: add hailstorm super`).
- Issue/card template (player-facing behaviour, acceptance criteria, files touched, owner, reviewer, test plan).
- Labels: `role1`, `role2`, `role3`, `role4`, `contract-change`, `balance`, `mobile`, `bug`, `playtest`.
- Review matrix: Role 2 and Role 3 review each other for gameplay; Role 1 reviews UI/save changes; you review everything that touches shared code or mobile impact.
- CI: lint, headless smoke test, unit tests, screenshot artifacts, and a nightly bot sweep recording win time and lowest HP.

### 3.3 Shared interface changes
You make the first change on `main` whenever a shared format or API must change (see contract section 7). Priority interface tasks that unblock the others:
1. `save.py` skeleton with v2 schema and `migrate` (Role 1 completes it).
2. `Game.emit(name, **ctx)` hook bus with the hook names in the contract.
3. Data-table loading for `SKILLS`, `SUPERS`, `ENEMIES`, `BOSSES`, `MODES` with schema validation at start-up (clear error messages; invalid entries skipped in release, fatal in debug).
4. `input.py` action layer (below).

### 3.4 Input layer and mobile controls (`input.py`)
Replace direct keyboard reads with **actions**: `move_x`, `move_y` (floats), `confirm`, `back`, `pause`, `reroll`, `pick_1/2/3`, `menu_up/down/left/right`.
- Sources: keyboard, gamepad, mouse and **touch**. In pygame-ce touch arrives as finger events (`FINGERDOWN/UP/MOTION`) and/or emulated mouse events depending on platform; handle both and test on a real device.
- **Virtual joystick:** floating stick appears where the left thumb touches (left half of screen), dead zone, outputs a normalised vector. Draw it translucent; an option to fix its position.
- Buttons: pause (top-right, 24x24 min), reroll on level-up screen. Cards and menu items are tap targets (Role 1's `ui.py`).
- Layout: the game is a fixed 320x180 landscape canvas. Decide portrait/landscape early: **recommendation: landscape only**, with safe-area insets (notches) respected by keeping HUD 8 px from edges.
- Upscale with integer scaling when possible; letterbox otherwise. Test small phones (text is a 3x5 pixel font: check readability at physical size, add a "large text" setting if needed).

### 3.5 Native mobile build (Android first)
Honest status: this is the highest-risk workstream. Findings reported in public sources (verify yourself; none of it was tested by the author of this document):
- Android packaging of pygame goes through Buildozer / python-for-android. One 2026 write-up says the working combination is **Python 3.11, Cython below 3.0, JDK 17**, and that crashes hide Python errors so you need `adb logcat`. A forum report says the pygame recipe is deprecated and incompatible with Python 3.13, and another poster hit pixel-art scaling issues with pygame-ce.
- iOS: the `pygame-ios` tool runs pygame-ce games in an Xcode project (needs macOS + Xcode, only certain pygame-ce versions). Its own page says it is not well tested, not production ready, and App Store builds are untested.
- The alternative frameworks (e.g. Kivy) mean rewriting rendering and the event loop; treat that as a last resort, not the plan.

Tasks:
1. **Spike (first, timeboxed):** build the *current* game into an APK, run it on a real Android phone, record: does it start, frame time, touch events received, audio works, save path writable. Write results in `docs/mobile-spike.md`.
2. Pin the toolchain (Python, Cython, JDK, NDK, pygame-ce version) in the repo; build in CI; publish debug APKs as artifacts.
3. Fix mobile blockers found: save path (use the app's writable directory; coordinate with Role 1), start-up cost (pre-render or cache the music if generation takes more than ~1 s on the phone; lazy-load tracks), lifecycle (pause on app background/foreground events), orientation lock.
4. Performance: measure on the device with 150 enemies. If slower than ~25 ms/frame, reduce enemy cap on mobile, particle caps and effects; add a "performance mode" setting. Keep one codebase; platform differences go behind constants.
5. iOS only if the product decision says so; needs Mac access and a signing setup. Do not promise App Store release.
6. Document the exact build commands and troubleshooting in `docs/building.md`.

### 3.6 Roadmap and milestones
Maintain `docs/roadmap.md`. Suggested milestones:
- **M0 Foundation:** module split, CI, save v2, hook bus, data tables, input layer, mobile spike.
- **M1 Vertical slice:** one menu unlock (Role 1), one new skill + one super skill (Role 2), one enemy twist + one boss change (Role 3), all working together on desktop and on a phone.
- **M2 Content batch 1:** 3 to 4 skills, 2 supers, 2 enemies, 1 twist per role; skill book; settings.
- **M3 Infinity mode:** reuse the combat/spawn systems; records and score; 20-minute stress test.
- **M4 Mobile polish:** touch UX, performance mode, safe areas, store-ready assets (icon, splash).
- **M5 Release candidate:** balance pass, accessibility options, bug bash, packaged builds.
Every milestone has a **playable build** and a written playtest.

### 3.7 Playtest process
- Cadence: weekly internal playtest of the latest `main` build; at least 2 external testers per milestone.
- Capture with `docs/playtests/YYYY-MM-DD.md` using the template in section 6.
- Convert every actionable finding into a card with a label; unactionable ones are logged with a reason.
- Track metrics (add lightweight local logging, no personal data): run length, death time, level reached, skills taken, super skills reached, quit points. Use bot sweeps for regression, humans for feel.

### 3.8 Balance ownership
One owner for global numbers (you). Roles tune inside their tables; **cross-role effects** (a skill that breaks a boss, a twist that breaks a skill) come to you. Maintain `docs/balance-baseline.md` with the standard-run baseline: "sensible picks" bot wins at about 4:20 to 5:00; lowest HP often 15 to 60 of 100; random picks win about 5:30 or die; Lich fight about 25 to 45 s. Re-run after every merge that touches combat.

## 4. Files you own
`docs/*` (design docs, roadmap, decisions log, playtests, building, mobile-spike, balance-baseline), `game.py`, `entities.py`, `systems/combat.py`, `input.py`, `main.py`, CI config, build config (`buildozer.spec` or equivalent), icons/splash, `CRYPT_RUSH_CONTEXT.md` and `00_SHARED_CONTRACT.md` (keep them current).

## 5. Merge checklist (every PR)
- [ ] Targets `main` from a role branch; description has behaviour, acceptance criteria, files, tests.
- [ ] CI green: smoke test, unit tests, screenshots attached.
- [ ] Contract unchanged, or a `contract-change` issue was approved and merged first.
- [ ] Old save loads; new fields have defaults.
- [ ] Complete headless run finishes; standard run still ends with Lich victory.
- [ ] Frame time within budget (150 enemies); caps untouched.
- [ ] Touch and keyboard both work for new UI; text uses the allowed character set.
- [ ] Balance numbers before/after recorded; baseline still met (or change explained).
- [ ] Docs updated (context file sections 5, 8, 11 as relevant).
- [ ] Two different roles' work still combine (test with a super skill + new enemy + a twist active).

## 6. Templates

### Playtest note
```
Date / build / device / tester (first name or alias only):
Mode / run length / result:
What felt great:
What felt bad or confusing (with timestamps):
Deaths: cause and moment:
Skills taken / supers reached:
Performance (smooth / stutter, device):
Bugs (steps to reproduce):
Suggested cards:
```
### Decision log entry (`docs/decisions.md`)
```
ID / date / owner:
Question:
Options considered:
Decision and reason:
Affected roles / files:
Revisit when:
```

## 7. Open decisions you must resolve (assumptions the role files use)
1. Infinity entry: menu unlock after first win AND continue option on the victory screen (assumed both).
2. Super skills keep their ingredient skills (assumed).
3. "Unlocked at specific levels" = skill levels with optional minimum player level (assumed).
4. Android first; iOS later and optional (assumed).
5. Landscape only (recommended).
6. Whether a rotating final boss is allowed in standard mode (assumed no: Lich only).

## 8. Pitfalls
- Do not let roles drift for days; merge small slices daily and rebase often.
- Do not accept "works on my machine": every feature needs a headless run, and every milestone a device run.
- Keep `CRYPT_RUSH_CONTEXT.md` honest: it lists what is unverified; remove an item only after it is verified.
- Mobile surprises: frame time, audio start-up latency, touch events, save location, app lifecycle. Measure on hardware early.
- Dependencies are risks on mobile: every new package needs approval and a build test.
- Avoid scope creep: new modes or characters wait for M2+.

## 9. Skills to consult (Role 4)

Read the shared note in 00_SHARED_CONTRACT.md section 12 first (how to load or find skills).

Likely relevant skills (names from the repo catalog, UNVERIFIED; confirm before use):
- `pygame-core`: loop, display scaling, event handling (the one skill known to be read).
  Use it for: the module split, display/scaling behaviour, headless testing.
- `input-systems`: touch, virtual joystick, gamepad, action mapping.
  Use it for: `input.py` and mobile controls.
- `prototype-fast` / `game-jam`: scoping, vertical slices, cutting features.
  Use it for: roadmap milestones and deciding what to cut.
- Any mobile/packaging or build-related skill the library offers: search the catalog for
  "android", "mobile", "build" or "export" and read what exists. If none applies to pygame-ce,
  rely on the Buildozer / python-for-android notes in this file and test on a real device.

What to look for in them: how to structure a vertical slice; touch control layouts;
how to keep the game playable on low-power phones.

Rules: you own the contract; if a skill conflicts with it or with measured device
behaviour, the contract and your measurements win. Record the conflict in docs/decisions.md.

## 10. Starter prompt for your AI
> "I own Role 4 (integration and game direction) of CRYPT RUSH. Read ../../../00_SHARED_CONTRACT.md, CRYPT_RUSH_CONTEXT.md and ROLE4_INTEGRATION_DIRECTION.md. First split crypt_rush.py into the module layout with zero behaviour change and a seeded before/after comparison, then set up tests, CI and the screenshot/bot scripts. In parallel, run the Android build spike and write docs/mobile-spike.md. Do not start feature work until the split is merged."


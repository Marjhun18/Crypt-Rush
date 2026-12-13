# AI Update Log

### 2026-12-11 ├óΓé¼ΓÇ¥ Room 4 claim recorded
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/CLAIM_STATUS.md` ├óΓé¼ΓÇ¥ recorded the room claim on `main` at 2026-12-11 05:05:11 UTC.
- Validation: `origin/main` fetched successfully; the room lock was OPEN before this update. Publication pending.
- Follow-up: publish the claim commit so other clones can see the lock.

Every AI that changes project code, content, documentation, tests, or build
configuration must read this file first and append a dated entry in the same
work session. Record what actually changed and what was actually tested; never
claim a build, test, device check, or skill review that did not happen.

## Entry format

```text
### YYYY-MM-DD ├óΓé¼ΓÇ¥ short update title
- Room/owner: ...
- Changed: `path/file.py` ├óΓé¼ΓÇ¥ concise description
- Validation: exact checks run and result, or `not run` with reason
- Follow-up: unresolved issue or `none`
```

Keep entries append-only. Do not delete or rewrite earlier entries; add a
correction entry if something needs correcting. Do not log routine reads,
questions, or planning-only replies when no files changed.

### 2026-12-11 ΓÇö Room 3 claim recorded locally
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/CLAIM_STATUS.md` ΓÇö recorded the claim on `role3/room-claim`; publishing now.
- Validation: fetched `origin` and confirmed the shared room 3 status was OPEN. No tests run; no feature code changed.
- Follow-up: none; claim publication is in progress before feature work.

### 2026-12-11 ΓÇö Room 3 claim published
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/CLAIM_STATUS.md` ΓÇö marked the claim published after pushing `role3/room-claim` to `origin`.
- Validation: push succeeded and the branch tracks `origin/role3/room-claim`. No tests run; no feature code changed.
- Follow-up: none.

## 2026-12-11 ├óΓé¼ΓÇ¥ Project handoff baseline (retrospective)
- Room/owner: Integration / shared project baseline.
- Changed: Modular game package, four owner rooms, role briefs, shared contract,
  Android build staging, and skill-consultation notes were organized before
  this log existed. The standalone `SKILLS_TO_CONSULT_ALL_ROLES.txt` was split
  into the shared contract and role briefs, then removed.
- Validation: Python compile check and headless startup/one-frame smoke test
  passed after the room-package imports were aligned. The Android APK has not
  been revalidated on a device after this refactor.
- Follow-up: Android portrait/letterboxing, joystick visual behavior, and
  reported low frame rate remain open device-testing issues.

## 2026-12-11 ├óΓé¼ΓÇ¥ Room system prompts and update logging
- Room/owner: All four rooms / integration.
- Changed: Added a dedicated `SYSTEM_PROMPT.md` to each developer room, linked
  them from the room index and role briefs, and established this append-only
  update log in the shared contract.
- Validation: Prompt paths, role-to-room mapping, and relative context links
  checked against the repository layout.
- Follow-up: Team should review the prompts and confirm role names/ownership
  before the first shared GitHub push.

## 2026-12-11 ? Per-room AI prompts and update-log workflow
- Room/owner: All rooms / integration.
- Changed: Added `SYSTEM_PROMPT.md` to each owner room; prompts require reading
  project context and the log, truthful skill verification, addressing the user
  as Master, and asking for the next idea after onboarding when no task is given.
  Added role-brief links to the prompts and log rule to the shared contract.
  Updated room indexes and used import-safe `roleN_...` directory names.
- Validation: `py -3.13 -m compileall -q game main.py crypt_rush.py` passed; headless `Game()` initialization and one-frame smoke check passed after room rename.
- Follow-up: Team should review and adopt the prompts before shared work.

## 2026-12-11 - Room-claim onboarding and role-specific suggestions
- Room/owner: All four rooms / integration.
- Changed: Updated each room system prompt so a first-clone user claims `I own room N` before onboarding; after the matching claim, the AI reads the listed context and responds with verified-reading status, role-specific feature ideas, and a question for Master's preference/own idea.
- Validation: Checked room numbers and suggestions against each room's role brief and the shared project context; verified each prompt path exists.
- Follow-up: Team should use the exact room-claim phrase when opening a fresh clone.

## 2026-12-11 - Room claim instructions in room index
- Room/owner: Integration / shared onboarding.
- Changed: Added the exact `I own room 1` through `I own room 4` claim phrases to `game/rooms/README.md`.
- Validation: Confirmed the index links to all four numbered room prompts and role briefs.
- Follow-up: None.

## 2026-12-11 - Claimed-room locks and emergency assist
- Room/owner: All four rooms / integration.
- Changed: Added per-room `CLAIM_STATUS.md` files and `ROOM_CLAIMS.md`; prompts now require room claim, published lock check, exact `ROOM N CLAIMED ?` first line, and explicit `assist room N` emergency workflow.
- Validation: Pending prompt/claim-status checks.
- Follow-up: Claim visibility depends on publishing/fetching the shared Git remote; this local checkout currently has no remote configured.

## 2026-12-11 - Claim-status validation and room index
- Room/owner: All rooms / integration.
- Changed: Indexed each room's claim-status file and documented shared-lock visibility, release, and emergency assist in `game/rooms/README.md`.
- Validation: Verified all four room directories contain a status file, role brief, and system prompt; checked claim phrase and response header per room.
- Follow-up: Current checkout has no Git remote, so claims remain local until the shared remote is configured and the lock commit is published.

## 2026-12-11 - Automatic room-prompt selection
- Room/owner: All rooms / integration.
- Changed: Added root `AGENTS.md` so the AI selects and reads the matching room prompt from `I own room 1-4`; users no longer need to open prompt files manually.
- Validation: Checked all four prompt/brief/status paths against the current tree; verified the automatic claim/assist and log instructions are present.
- Follow-up: Repository must include this file on the shared branch for fresh clones to use it.

### 2026-12-11 ΓÇö Fix game entry-point facade lookup
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/core.py` ΓÇö `main()` lazily imports the composed `Game` facade before starting it, fixing the NameError from both launchers.
- Validation: not run yet.
- Follow-up: run launcher and headless smoke checks.

### 2026-12-11 ΓÇö Fix UI upgrade lookup and document AI Git workflow
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/ui.py` ΓÇö import `UP_BY_KEY` used by the run HUD; `game/rooms/role4_marjhun_integration/core.py` ΓÇö lazy import of the composed `Game` facade in `main()`; `AGENTS.md` ΓÇö AI-only pull-before and commit/push-after workflow with safeguards.
- Validation: compileall passed; imports of game.Game, main, and UIMixin passed; dummy-driver Game().step(1/60) rendered one title frame.
- Follow-up: verify on the normal display; headless validation does not establish device/display behavior.
### 2026-12-11 ΓÇö Fix missing shop data import
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/core.py` ΓÇö import `META` from the owning Role 1 content module, fixing shop keyboard navigation and existing shop touch/menu references.
- Validation: `py -3.13 -m compileall -q game main.py crypt_rush.py` passed; dummy-driver shop entry/down navigation and five play frames passed.
- Follow-up: run a complete human playthrough on the normal display to reveal any remaining runtime issues.
### 2026-12-11 ΓÇö Preserve aspect ratio in resizable game window
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/core.py` ΓÇö render through fixed 320x180 logical canvas, scale uniformly to fit the resizable window, and center with black letterboxing instead of binding game drawing to SDL's stretched scaled surface.
- Validation: compileall passed; dummy-driver resize to 1600x630, draw, and presentation passed.
- Follow-up: visually verify resizing/fullscreen on the user's display; pixel-art output is nearest-neighbor scaled.
### 2026-12-11 ΓÇö Make playfield adapt to portrait and landscape windows
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/core.py` ΓÇö dynamic logical canvas follows resizable window dimensions at the game's pixel scale, updates imported W/H constants, and uses the entire window rather than letterboxing; player remains centered on resize; touch coordinates map to the adaptive viewport.
- Validation: compileall passed; dummy-driver portrait (720x1280 => 180x320 logical) and wide (1600x700 => 400x175 logical) draw/present checks passed.
- Follow-up: playtest on actual device in portrait/landscape; narrow-screen HUD/menu readability and combat balance may need responsive adjustments.

### 2026-12-11 - Room 3 claim merged to main
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/CLAIM_STATUS.md` and this log ΓÇö integrated the published claim into `main` at Master's request.
- Validation: merged `role3/room-claim` onto the latest fetched `origin/main`; publication to `origin/main` pending. No tests run; no feature code changed.
- Follow-up: push the merge commit to `origin/main`.

### 2026-12-11 - Room 3 data-driven enemy definitions
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/enemies.py`, `content.py`, `enemy.py`, and `world.py` ΓÇö moved enemy stats, AI parameters, tags, and spawn-weight curves into definitions; wired entity creation and current spawn/movement behavior to that data.
- Validation: `git diff --check` passed. Tests were not run.
- Follow-up: run a standard-mode smoke test and balance comparison when requested; event timelines and boss phases remain in their existing code.

### 2026-12-11 - Standard timeline events moved to mode data
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/modes.py` and `world.py` ΓÇö moved the five Standard event definitions into `MODES` and made the director dispatch line, ring, and boss events from their data.
- Validation: `git diff --check` passed. Tests were not run.
- Follow-up: smoke-test event timing and formations when requested; boss phases and Infinity mode remain future work.

### 2026-12-11 - Lich boss phases moved to data
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/bosses.py`, `data/enemies.py`, `enemy.py`, and `world.py` ΓÇö moved the Lich phase thresholds, speed, attack intervals, patterns, and summons into boss data; added conditional emit calls for spawn, phase, and kill hooks.
- Validation: `git diff --check` passed. Tests were not run.
- Follow-up: the shared `Game.emit` hook bus is not implemented in the current integration code, so the conditional hook calls are dormant until Role 4 adds that API; playtest and compare the Lich fight when requested.
### 2026-12-11 - Added FAST ROUND twist
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/modes.py` and `world.py` ΓÇö added a FAST ROUND event at 120 seconds that raises enemy movement speed by 30% for 40 seconds and displays its warning banner.
- Validation: `git diff --check` passed. Tests were not run.
- Follow-up: add the visible twist timer/tint with Role 4 UI; complete the vertical slice with a new enemy and a boss attack change.

### 2026-12-11 - Room 3 vertical-slice content
- Room/owner: Room 3 / Patrick Paton-og; approved additive Role 4 art/UI integration.
- Changed: `data/enemies.py`, `data/bosses.py`, `enemy.py`, `world.py`, `game/art.py`, `role4_marjhun_integration/ui.py`, and this brief ΓÇö added the ranged Shooter with a first-seen banner and 0.55 s firing telegraph, visible FAST ROUND timer/tint, a 120-bullet cap, and a phase-2 telegraphed Lich charge.
- Validation: `git diff --check` passed. Tests and gameplay checks were not run.
- Follow-up: playtest the Shooter/twist/boss charge and tune balance. `Game.emit` remains absent, so conditional gameplay hooks are dormant.

### 2026-12-11 ΓÇö Keep responsive UI proportions across aspect ratios
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/core.py` ΓÇö size the dynamic world canvas from a stable 320x180 minimum logical viewport: landscape expands width while keeping 180 logical height; portrait expands height while keeping 320 logical width. Prevents short-wide windows from compressing the title/menu layout while preserving full-window playfield coverage.
- Validation: compileall passed; draw/present checks passed at 1330x490 (489x180 logical) and 720x1280 (320x569 logical).
- Follow-up: visually inspect menu/HUD at additional phone sizes and verify gameplay on device.
### 2026-12-11 ΓÇö Resize full-screen overlays with the adaptive canvas
- Room/owner: Room 4 / Marjhun.
- Changed: `game/art.py` ΓÇö added `Art.resize()` to rebuild vignette, pause dim, flash, and tint buffers to viewport size; `game/rooms/role4_marjhun_integration/core.py` ΓÇö refresh art overlays whenever the adaptive playfield changes dimensions.
- Validation: compileall passed; dummy-driver resize to 1085x780 produced matching (320x230) canvas/dim/vignette surfaces and rendered the pause screen.
- Follow-up: verify on device; continue checking effects at portrait and unusual aspect ratios.

### 2026-12-11 - Added Infinity mode gameplay core
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/modes.py`, `world.py`, and `ROLE3_ENEMIES_BOSSES_MODES.md` ΓÇö added unlocked mode start/Standard-win continuation, 60-second rounds, every-third-round twists, every-fifth-round bosses and free cards, bounded scaling, Infinity gold, and score result data.
- Validation: `git diff --check` passed. Tests and gameplay checks were not run.
- Follow-up: Role 1/4 must wire menu and victory entry, score display, and persistent Infinity records; current save helpers do not provide the required record API.

### 2026-12-11 ΓÇö Add studio splash and title fade-in
- Room/owner: Room 4 / Marjhun.
- Changed: `game/data/somehow_studios.jpg` ΓÇö added the supplied studio card; `game/rooms/role4_marjhun_integration/core.py` and `ui.py` ΓÇö show the card on launch, fade to black, then fade in the CRYPT RUSH title; `buildozer.spec` ΓÇö include JPEG assets in Android packages.
- Validation: `py -3.13 -m compileall -q game main.py crypt_rush.py` passed; dummy-driver startup loaded the 1344x756 splash and the 2-second transition reached the title state with fade active.
- Follow-up: verify splash timing and asset inclusion in an Android build/device launch.
### 2026-12-11 ΓÇö Slow down and fade in studio splash
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/core.py` and `ui.py` ΓÇö start on black, fade the Somehow Studios image in over 1 second, hold it until 3.5 seconds, fade it to black through 4.5 seconds, then fade the game title in over 1 second.
- Validation: compileall passed; dummy-driver checks confirmed splash startup, transition to title after 4.5 seconds, and fade completion.
- Follow-up: review splash pacing on the actual display.
### 2026-12-11 ΓÇö Correct studio splash fade direction and pacing
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/ui.py` ΓÇö fade the studio image up from black over 0.5 seconds, hold it briefly, and fade it back to black over 0.5 seconds; `core.py` ΓÇö shorten splash completion to 2.5 seconds and title fade-in to 0.5 seconds.
- Validation: compileall passed; dummy-driver startup began in splash state and transitioned to title with fade after 2.6 seconds.
- Follow-up: review timing on the actual display.

### 2026-12-11 - Added an alternate Infinity boss
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/bosses.py`, `enemy.py`, and `world.py` - added the Bone Warden with a distinct two-phase attack/summon pattern, allowed Infinity boss spawns to select a boss definition, announced each selected boss by name, and documented the rotation. It reuses the existing boss sprite and supported attacks.
- Validation: `git diff --check` passed. Tests and gameplay checks were not run.
- Follow-up: playtest the Bone Warden in a later Infinity boss round and tune its summon/attack pacing.

### 2026-12-11 - Added the Infinity SWARM twist
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/modes.py`, `world.py`, and `ROLE3_ENEMIES_BOSSES_MODES.md` - added a 40-second SWARM twist that doubles spawn pressure and halves regular enemy HP; Infinity's spawn cap still applies. Infinity now alternates SWARM and FAST ROUND on twist rounds.
- Validation: `git diff --check` passed. Tests and gameplay checks were not run.
- Follow-up: playtest SWARM at low and capped Infinity spawn rates; adjust pacing if needed.

### 2026-12-11 - Guaranteed Infinity boss spawns at the enemy cap
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/world.py` and `ROLE3_ENEMIES_BOSSES_MODES.md` - queue boss rounds, free a slot by removing the farthest regular enemy if the 170-enemy cap is full, and award the free card only after the boss spawns.
- Validation: forced a full-cap boss round and confirmed the boss and card appeared while live enemies stayed capped at 170; a headless Standard run reached Lich victory at 241.5 s; a headless 20-minute Infinity run reached round 20 and spawned all four scheduled bosses without exceptions. Infinity damage was disabled for the stress run. Update-only timing in a repeat run: mean 0.304 ms, p95 0.438 ms, p99 0.582 ms, max 1.686 ms. Rendering and device performance were not measured.
- Follow-up: verify normal-player balance and performance on an Android device; an earlier instrumented stress pass had a transient 16.89 ms update spike, not repeated in the timing pass.

### 2026-12-11 - Added the three-boss Standard sequence
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/bosses.py`, `data/modes.py`, `world.py`, and `ROLE3_ENEMIES_BOSSES_MODES.md` - Standard now chains the Lich, Bone Warden, and new Crypt Matriarch with seven-second transitions; regular spawn weights shift and remaining/new enemies gain HP/speed after the first two bosses. The Matriarch is the Standard finale.
- Validation: headless Standard simulations spawned bosses in order (Lich, Bone Warden, Crypt Matriarch) and won at 274.0/286.7 seconds; spawn-weight checks and active-enemy HP checks confirmed both phase shifts; a targeted Matriarch AI check reached phase 2, fired bullets, and summoned Shooters; a 20-minute Infinity regression reached round 20 and rotated Lich/Warden/Matriarch/Lich while capped at 170 enemies. No mobile/device checks were run.
- Follow-up: Role 4 must sync `00_SHARED_CONTRACT.md` and `CRYPT_RUSH_CONTEXT.md` with the new Standard finale; tune the longer run with normal-player playtests.

### 2026-12-11 - Fix mobile touch handling and joystick visual
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/core.py` — `finger_coords()` now maps SDL2 normalized finger coords (0..1) to current logical canvas (W,H) instead of window size; all touch hit areas (title, shop, levelup, pause, result) made proportional to dynamic logical dimensions. `game/rooms/role4_marjhun_integration/ui.py` — joystick visual now follows `touch_origin` (thumb position) with a moving knob offset by `touch_pos`; fixed position fallback when not dragging.
- Validation: compileall passed; dummy-driver smoke test (2s play) passed; touch coordinate logic verified for adaptive canvas.
- Follow-up: rebuild Android APK and test on device for orientation, joystick feel, pause/resume, and frame time.

### 2026-12-11 - Room 1 claim recorded on feature branch
- Room/owner: Room 1 / onnilloufernandez.
- Changed: `game/rooms/role1_onnillou_meta/CLAIM_STATUS.md` - recorded the Room 1 claim on branch `role1/room-claim` at 2026-12-11T15:12:47Z.
- Validation: fetched `origin/main` and confirmed the worktree was clean with Room 1 OPEN before this claim. No feature code or tests changed.
- Follow-up: publish the claim branch; then begin only after the shared lock is visible at `origin/role1/room-claim`.

## 2026-12-11 - Android APK handoff notes
- Room/owner: Room 4 / Marjhun integration.
- Changed: Added `ANDROID_APK_HANDOFF.md` with the successful debug APK details, historical startup crash/fix, build environment and command, current mobile issues, source-vs-APK freshness caveat, and next-session device QA checklist.
- Validation: Confirmed the APK exists, checked archive/hash earlier, and cross-checked build settings against `buildozer.spec` and `android/build_android_wsl.sh`; no new Android build was run.
- Follow-up: Rebuild current source and re-test orientation, joystick rendering, and measured performance on a phone.

### 2026-12-11 - Added distinct boss sprites
- Room/owner: Room 3 / Patrick Paton-og; Room 4 emergency assistant scope recorded, owner/status unchanged.
- Changed: Room 3 `data/bosses.py` and `enemy.py` now provide a sprite key per boss; `game/art.py` pre-renders Bone Warden and Crypt Matriarch sprites with flash frames; Room 4 `ui.py` selects frames by the enemy's sprite key; Room 4 `CLAIM_STATUS.md` records the narrow assistance scope.
- Validation: `git diff --check` passed. Gameplay/rendering tests were not run.
- Follow-up: visually inspect the three boss sprites in a live run and tune pixel shapes if needed.

### 2026-12-11 - Added Infinity mode selection to the menu
- Room/owner: Room 1 / Onnillou and Room 4 / Marjhun assisted by Patrick Paton-og; room owners/statuses unchanged.
- Changed: Room 1 `menu.py` and role brief now provide a MODES entry with Standard and a locked-until-first-win Infinity option; Room 4 `core.py` and `ui.py` wire keyboard and touch input to the mode screen and `start_mode("infinity")`; both claim files record the narrow assist scope.
- Validation: `git diff --check` passed. Gameplay/UI tests were not run.
- Follow-up: manually verify locked/unlocked mode selection with keyboard and touch after a Standard win.

### 2026-12-11 — Room 2 claim recorded locally

- Room/owner: Room 2 / benenor3nz (Justin — Skills & Super Kills).
- Changed: `game/rooms/role2_justin_skills/CLAIM_STATUS.md` — recorded Room 2 ownership on branch `role2/room-claim`.
- Validation: Confirmed the shared Room 2 lock was OPEN, fetched and pulled the latest `origin/main`, and created the claim branch. No tests run.
- Follow-up: Publish the claim branch so the team can see the ownership record.

### 2026-12-11 - Fix boss labels and differentiate signature attacks
- Room/owner: Room 3 / Patrick Paton-og; Room 4 emergency assistant scope recorded, owner/status unchanged.
- Changed: Room 3 `data/bosses.py`, `enemy.py`, and `world.py` define each boss's UI name and unique Bone Barrage/Silk Fan signatures with warnings and distinct projectile kinds; Room 4 `ui.py` displays the active boss name and renders attack-specific telegraphs/projectiles; Room 3 brief documents the behavior; Room 4 claim status extends the existing assistance scope.
- Validation: `git diff --check` passed. Gameplay and rendering checks were not run.
- Follow-up: visually confirm the names and attack warning readability in a live run.

### 2026-12-11 — Visual clarity rules applied to gems and enemy bullets
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/ui.py` — XP gems now use light blue (small), green (medium), yellow (large) with faceted crystal look; NO red/orange for pickups. Heal gems use pink cross. Enemy projectiles drawn LAST (after particles, texts, before vignette) with black outline ring, pulsing radius 4-5, danger colors (red/orange core, black outline). Spit projectiles use cyan core with dark cyan outline.
- Validation: compileall passed; dummy-driver headless smoke test (10 frames, full state flow splash→title→modes→play) passed; no runtime errors.
- Follow-up: rebuild Android APK and verify on device; check visual hierarchy in dense combat.
### 2026-12-11 - Add the Ashen Depths second world
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/modes.py` and `world.py` add a second Standard world after the Crypt Matriarch and extend the boss sequence through the Rift Stalker; `data/enemies.py` and `world.py` add Wraiths, telegraphed charging Crypt Hounds, and three-shot Ember Adepts with world-specific spawning; `data/bosses.py` adds Ash Colossus, Mire Matron, and Rift Stalker with distinct signature attacks and summons; `game/art.py` adds procedural sprites for the new monsters and bosses; the Room 3 brief documents the new progression.
- Validation: `git diff --check`, Python syntax parsing, and sprite-row width checks passed. Gameplay/rendering and balance checks were not run.
- Follow-up: play through both Standard worlds and tune the longer run, new enemy pressure, boss damage, and mobile readability.

### 2026-12-11 - Fix World 2 Crypt Hound crash
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/enemies.py` gives Crypt Hounds the weave parameters required by their chase movement helper, alongside their charge settings.
- Validation: A headless Standard handoff simulation reproduced `KeyError: 'weave_frequency'` after the third boss. After the fix, the simulation advanced 12 seconds into Ashen Depths, updated and rendered the Ash Colossus, Crypt Hounds, and other new enemies without exceptions. `git diff --check` passed. Full-run balance and device checks were not run.
- Follow-up: playtest both worlds and tune the longer Standard run.

### 2026-12-11 - Add HAILSTORM data and readiness checks
- Room/owner: Room 2 / benenor3nz.
- Changed: `game/rooms/role2_justin_skills/content.py` adds the HAILSTORM super definition with permanent `multi`/`rate` ingredient IDs, level 8 readiness, retained ingredients, and the `on_fire:hailstorm_ring` hook declaration; `tests/test_role2_skills.py` adds schema, recipe, player-level, and duplicate-ownership tests.
- Validation: `python -m py_compile` passed for the modified Room 2 modules and test; `python -m unittest discover -s tests -p "test_role2_skills.py" -v` passed all 9 tests; a dummy-driver 2-second gameplay smoke test reached 2.0 s in `play` with no exceptions.
- Follow-up: Commit `7af2f0f` was pushed to `role2/room-claim`. Room 4 has not implemented or approved `Game.emit`/`on_fire`, so the actual every-fourth-volley counter, 16-bolt ring firing effect, visible activation effect, and their gameplay tests remain blocked until that shared hook is available.

### 2026-12-11 - Complete Room 2 Phase 2 level-up offers
- Room/owner: Room 2 / benenor3nz.
- Changed: `game/rooms/role2_justin_skills/content.py` adds super readiness hints and descriptions while preserving legacy card exports; `game/rooms/role2_justin_skills/supers.py` owns the HAILSTORM definition; `game/rooms/role2_justin_skills/skills.py` adds validated offer generation/application, ready-super slot 1 guarantees, locked/maxed filtering, reroll preservation, weapon pity, and a distinct gold super-card frame; `tests/test_role2_skills.py` adds Phase 2 coverage.
- Validation: `python -m unittest discover -s tests -p "test_role2_skills.py" -v` passed all 18 tests; `python -m unittest discover -s tests -v` passed all 18 tests; `python -m py_compile` passed for the modified Room 2 modules and test; a dummy-driver 2-second gameplay smoke test reached 2.0 s in `play` with 1 bolt and no exceptions; `git diff --check` passed.
- Follow-up: HAILSTORM combat behavior remains blocked because Room 4 has not implemented or approved `Game.emit`/`on_fire`. No commit or push was performed.

### 2026-12-12 - Add ARMORED ROUND twist
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/modes.py` adds a 40-second ARMORED ROUND twist, schedules it at 210 seconds in Standard, and includes it in Infinity's rotating twists; `ROLE3_ENEMIES_BOSSES_MODES.md` documents the behavior.
- Validation: `git diff --check` passed. Gameplay tests were not run.
- Follow-up: Play through the 210-second Standard event and later Infinity twist rounds to tune the 1.6x HP multiplier.

### 2026-12-12 - Add Bone Splitter enemy
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/enemies.py` adds a capped Bone Splitter and non-natural-spawn Bone Fragment; `world.py` spawns up to two fragments on parent death while respecting the 150-enemy cap; `game/art.py` adds procedural sprites; the Room 3 brief documents the new enemy.
- Validation: `git diff --check` passed. Gameplay tests were not run.
- Follow-up: Playtest fragment behavior and confirm the enemy cap during dense scenes.

### 2026-12-12 - Record Room 2 early-upgrade assistance
- Room/owner: Room 2 / benenor3nz; Patrick Paton-og assisting at Master's request.
- Changed: `game/rooms/role2_justin_skills/CLAIM_STATUS.md` records assistance to improve early-run upgrade impact and group clearing. The Room 2 owner and CLAIMED status are unchanged.
- Validation: fetched origin and confirmed Room 2 remains CLAIMED by benenor3nz. No tests run; no feature code changed.
- Follow-up: Publish the assistance record before upgrade edits.

### 2026-12-12 - Improve early group-clearing upgrades
- Room/owner: Room 2 / benenor3nz; Patrick Paton-og assisting at Master's request.
- Changed: `game/rooms/role2_justin_skills/skills.py` guarantees one group-clearing weapon in early offers until one is owned; `content.py` makes Multi Bolt add two projectiles at level 1 and one per later level; the Room 2 brief and `tests/test_role2_skills.py` document and cover the tuning.
- Validation: `python -m unittest discover -s tests -v` passed all 19 tests; `python -m compileall -q game tests` passed; `git diff --check` passed. A human playtest was not run.
- Follow-up: Play a fresh run and check how the guaranteed early group-weapon choice feels against the opening waves.

### 2026-12-12 - Restore default skills in level-up offers
- Room/owner: Room 2 / benenor3nz; Patrick Paton-og assisting at Master's request.
- Changed: `game/rooms/role2_justin_skills/skills.py` treats skills marked `unlock: default` as available even when an older save's unlocked list contains only POWER BOLT and RAPID FIRE; `tests/test_role2_skills.py` covers default availability and continued filtering for a gated skill.
- Validation: `python -m unittest discover -s tests -v` passed all 20 tests; `python -m compileall -q game tests` passed; `git diff --check` passed.
- Follow-up: Verify available upgrade variety in a fresh game run.

### 2026-12-12 - Record emergency assistance for Infinity issues
- Room/owner: Room 1 / Onnillou and Room 4 / Marjhun; Patrick Paton-og assisting at Master's request.
- Changed: `game/rooms/role1_onnillou_meta/CLAIM_STATUS.md` records assistance for Infinity records and discovery persistence; `game/rooms/role4_marjhun_integration/CLAIM_STATUS.md` records assistance for the victory-screen continuation route. Both room owners and statuses are unchanged.
- Validation: Pulled latest `origin/main`; confirmed Room 1 is OPEN and Room 4 remains CLAIMED by Marjhun. No tests run; no feature code changed in this entry.
- Follow-up: Publish the assistance record before editing feature files.

### 2026-12-12 - Fix Infinity records, discovery saves, and continuation
- Room/owner: Room 1 / Onnillou and Room 4 / Marjhun; Patrick Paton-og assisting at Master's request.
- Changed: `game/shared.py` adds the v2 save schema, tolerant migration, mode record updates, and persistent enemy/boss collections; Room 3 `world.py` saves discovery and mode records and carries all six Standard bosses into Infinity continuation; Room 4 `core.py` and `ui.py` expose keyboard and touch continuation after a Standard victory; `tests/test_infinity_persistence.py` covers migration, Infinity records, and collection persistence.
- Validation: `python -m unittest discover -s tests -v` passed all 20 tests; `python -m compileall -q game tests` passed; `git diff --check` passed. Gameplay/device playtesting was not run.
- Follow-up: Play a Standard victory and continue into Infinity; confirm records and discovered IDs survive a process restart.

### 2026-12-12 - Add Mire Wisp healer
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/enemies.py` and `world.py` add a capped Ashen Depths healer with a visible 0.65-second radius warning that heals up to three nearby regular enemies; `game/art.py` adds its procedural sprite; the Room 3 brief documents the behavior.
- Validation: `git diff --check` passed. Gameplay tests were not run.
- Follow-up: Playtest the healing radius, target priority, and warning readability in a full Standard run.

### 2026-12-12 - Integrate Cinder Husk on current main
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/data/enemies.py`, `data/modes.py`, and `world.py`, plus `game/art.py` and the Room 3 brief, add Cinder Husk alongside the already merged Mire Wisp; update log records the branch integration.
- Validation: `python -m unittest discover -s tests -v` passed all 22 tests; `python -m compileall -q game tests` passed; `git diff --check` passed; a dummy-driver encounter confirmed the Cinder Husk telegraph, blast damage, and death sequence.
- Follow-up: Open a PR to merge the remaining local-only Cinder Husk feature into main.

### 2026-12-12 - Room 4 mobile UX overhaul and performance optimization
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/core.py` — forced landscape via SDL_ORIENTATIONS + FULLSCREEN|SCALED, fixed joystick position after first touch (larger 28px radius), added settings state with save/load/apply; `game/rooms/role4_marjhun_integration/ui.py` — pause menu with Continue/Settings/Give Up buttons, settings screen with Master/Music/SFX volume sliders, joystick size slider, Show FPS and Low FX toggles; HUD kills text moved to avoid pause button; mobile joystick and pause button redrawn; `game/audio.py` — added set_master_volume, set_music_volume, set_sfx_volume; `game/rooms/role2_justin_skills/skills.py` — capped particles (80) and texts (30) when low_fx enabled; `buildozer.spec` — version 0.1.1.
- Validation: compileall passed; dummy-driver smoke test (20 frames, full state flow splash→title→modes→play→pause→settings) passed; settings persist across runs; low_fx caps verified at 80/30.
- Follow-up: Rebuild Android APK and test on device for orientation, joystick feel, pause/settings menus, volume controls, and frame time.

### 2026-12-11 - Implement Room 1 Save System V2 migration
- Room/owner: Room 1 / onnilloufernandez.
- Changed: `game/rooms/role1_onnillou_meta/save.py` adds the V2 schema, legacy migration, validation, OS/app save-path resolution, `SaveData` legacy aliases, collection/unlock/run helpers, corrupt/unsupported-save handling, and atomic `.tmp`/`os.replace` writes; `game/shared.py` exposes compatibility `load_save`/`write_save` imports; `tests/test_role1_save.py` adds focused save tests; `ROLE1_META_PROGRESSION_MENUS.md` and `CRYPT_RUSH_CONTEXT.md` document the implemented API and format.
- Validation: `python -m compileall -q game main.py crypt_rush.py tests` passed; `git diff --check` passed; `python -m unittest discover -s tests -v` passed 28 tests. A dummy-SDL Game initialization plus legacy-save migration smoke reached `splash` and preserved gold 125 and one Standard win.
- Follow-up: save v2 is ready for Role 1 integration. Grimoire, records UI, settings UI, and future-screen migration remain intentionally unimplemented.

### 2026-12-11 - Add Room 1 Grimoire collection screen
- Room/owner: Room 1 / onnilloufernandez.
- Changed: `menu.py` adds the GRIMOIRE title entry, safe Role 2 skill/super collection state helpers, tabs, entry list, selected metadata panel, and Back navigation; `core.py` adds Grimoire state/input dispatch and mouse/touch title/tab/entry routing; `ui.py` dispatches Grimoire rendering; `tests/test_role1_grimoire.py` covers menu navigation, all 11 skills, HAILSTORM, states, missing collection data, persistence, mouse/touch, and headless drawing. Documentation was updated in `CRYPT_RUSH_CONTEXT.md`, the Role 1 brief, and this log.
- Validation: `python -m compileall -q game main.py crypt_rush.py tests` passed; `git diff --check` passed; `python -m unittest discover -s tests -v` passed all 37 tests. Dummy-SDL Grimoire rendering and navigation checks passed; no manual gameplay/device verification was performed.
- Follow-up: Room 2 must continue reporting `mark_skill_seen`, `mark_skill_maxed`, and `discover_super` through the existing save API when appropriate. No changes to skill combat mechanics or other Role 2/3/4 systems are included.

### 2026-12-12 - Add Room 1 Records and Settings screens
- Room/owner: Room 1 / onnilloufernandez.
- Changed: `game/rooms/role1_onnillou_meta/menu.py` adds read-only records rendering and V2-backed settings controls/reset; `game/rooms/role1_onnillou_meta/save.py` validates non-finite volume data; `game/audio.py` applies persisted music and SFX volumes; `game/rooms/role4_marjhun_integration/core.py` adds screen navigation and mouse/touch input; `game/rooms/role4_marjhun_integration/ui.py` dispatches the new screens and gates shake/flash visuals; `tests/test_role1_records_settings.py` covers both screens and persistence. Updated the Role 1 brief and `CRYPT_RUSH_CONTEXT.md`.
- Validation: `python -m unittest discover -s tests -p test_role1_records_settings.py -v` passed 13 tests; `python -m unittest discover -s tests -v` passed all 50 tests; `python -m compileall -q game tests main.py crypt_rush.py` passed; `git diff --check` passed. Automated headless checks only; no manual gameplay or device verification.
- Follow-up: Lifetime enemy-kill and boss totals are not currently persisted, so they are not shown. No other-role gameplay logic was changed.

### 2026-12-12 - Restore centered main menu position
- Room/owner: Room 1 / onnilloufernandez.
- Changed: `game/rooms/role1_onnillou_meta/menu.py` restores the title-menu text and selection-arrow horizontal coordinates while preserving the six options and existing vertical layout; no navigation or gameplay behavior changed.
- Validation: `python -m unittest discover -s tests -p test_role1_records_settings.py -v` passed 13 tests; `python -m unittest discover -s tests -p test_role1_grimoire.py -v` passed 9 tests; `git diff --check` passed.
- Follow-up: none.

### 2026-12-12 - Fix mode score records and modal input routing
- Room/owner: Room 1 / Onnillou, Room 3 / Patrick Paton-og, and Room 4 / Marjhun; Master authorized cross-room assistance.
- Changed: Standard runs now persist best score, wins, and fastest/best statistics from per-run values; Infinity records accept the save helper's supported legacy best_* payload shape; the records screen shows separate STANDARD SCORE and INFINITY SCORE entries. Removed a stray merge-marker line from this log.
- Validation: `py -3.13 -m unittest discover -s tests -p test_infinity_persistence.py -v` passed 2/2; `py -3.13 -m unittest discover -s tests -p test_role1_records_settings.py -v` passed 9/13 (four remaining failures assert the older settings-state API superseded by MenuKit); full suite ran 54 tests with 49 passing and 5 failures (the four legacy settings expectations plus a Grimoire description expectation stale against current skill content). `py -3.13 -m compileall -q game tests main.py crypt_rush.py` and `git diff --check` passed. No gameplay/device playtest was run.
- Follow-up: Align stale tests/settings UX with current MenuKit implementation; verify standard victory unlocks Infinity and both score records render/persist on desktop and Android.

### 2026-12-12 - Preserve Standard score with legacy record helper
- Room/owner: Room 3 / Patrick Paton-og; Master authorized cross-room assistance.
- Changed: `game/rooms/role3_patrick_world/world.py` now includes `best_score` in the Standard record payload so both the repository's legacy `shared.record_run` and the current Room 1 save helper persist it.
- Validation: `py -3.13 -m unittest discover -s tests -p test_role1_records_settings.py -v` passed 9/13; the four remaining failures are assertions for the older Settings state/input API replaced by MenuKit. `py -3.13 -m compileall -q game tests main.py crypt_rush.py` and `git diff --check` passed. No device/gameplay test was run.
- Follow-up: Verify Standard score persistence against a clean checkout of the published build.

### 2026-12-12 - Finish responsive MenuKit settings and portrait layout
- Room/owner: Room 4 / Marjhun; user authorized Room 4 to work across rooms.
- Changed: `game/pause_menu.py` provides responsive Pause, Settings, and confirmation overlays; `game/rooms/role4_marjhun_integration/core.py` connects settings persistence, reset defaults, modal navigation, and resize reflow; `game/rooms/role4_marjhun_integration/ui.py` renders overlays; `game/rooms/role1_onnillou_meta/save.py` adds validated defaults for the settings controls; `buildozer.spec` enables all Android orientations; `tests/test_role1_records_settings.py` covers live settings, reset/progress preservation, and portrait/landscape reflow.
- Validation: targeted settings/records tests passed 14/14; `py -3.13 -m compileall -q game tests` passed. Full suite ran 55 tests with 54 passing; one existing Grimoire metadata expectation in `tests/test_role1_grimoire.py` expects old text and fails against current skill metadata. No Android build or device gameplay verification was performed.
- Follow-up: update the stale Grimoire description assertion separately and verify APK portrait/landscape behavior on-device.

### 2026-12-12 - Improve button hover, pause hotkey, and kills HUD placement
- Room/owner: Room 4 / Marjhun.
- Changed: `game/pause_menu.py` highlights focused/hovered buttons and the in-run pause control; `game/rooms/role4_marjhun_integration/core.py` updates title/mode selection on pointer hover and prevents Escape from being dispatched twice after it opens pause; `game/rooms/role4_marjhun_integration/ui.py` moves the kills counter from mid-screen to the upper-right HUD; `tests/test_role1_records_settings.py` adds an Escape-to-pause regression test.
- Validation: targeted settings/records tests passed 15/15; `py -3.13 -m compileall -q game tests` and `git diff --check` passed. Full suite ran 56 tests with 55 passing; one existing Grimoire description expectation is stale against current skill metadata. No device playtest was performed.
- Follow-up: update the stale Grimoire test and verify input/hover appearance on desktop and mobile.

### 2026-12-13 - Room 4-assisted skill and pickup expansion
- Room/owner: Room 2 / Benenor3nz; emergency assist by Master (Room 4 / Marjhun). Master designed and approved the added skill/pickup concepts; Room 4 implemented this pass. Room 2 ownership is unchanged.
- Changed: `game/rooms/role2_justin_skills/content.py` adds Arc Spark, Frost Nova, Rune Ward, Meteor Mark, Echo Shot, Soul Siphon, Scavenger, Last Stand, Watcher Eyes (eight orbiting eyes and three level-8 evolutions), and one-level ERROR 404. `expansion.py` adds their combat behavior, procedural attack/pickup visuals, sparse capped field XP gems, six temporary pickups, and ERROR 404 cooldown-only HUD display. `game/__init__.py` composes the expansion mixin; Room 4 UI draws the new world effects and accommodates the additional HUD icons. Procedural skill icons and generated chiptune cues were added. Regression assertions now follow the expanded skill roster and current metadata.
- Validation: `py -3.13 -m compileall -q game` passed; Room 2 tests passed 20/20; full test suite passed 56/56; headless game initialization/play/draw smoke test passed; targeted ambient drop and evolved-eye rendering smoke test passed; `git pull --rebase origin main` reported branch up to date after preserving/restoring the working tree. No Android build or device playtest was run.
- Follow-up: implement the broader level-5 evolution/combine-compatible super-skill system and 20–25-minute/boss pacing as a separate balanced pass; verify mobile performance and presentation. Do not push directly to main; publish this assist branch for review under the room ownership protocol.

### 2026-12-13 - Repair skill catalog file terminator
- Room/owner: Room 2 / Benenor3nz; Room 4 assistant, Master-authorized Room 2 assistance.
- Changed: `game/rooms/role2_justin_skills/content.py` removes an accidental literal `\\n` at EOF so the module remains valid Python.
- Validation: `py -3.13 -m compileall -q game` passed; full test suite passed 56/56.
- Follow-up: none.

### 2026-12-13 - Integrate verified Room 4 assist and repair startup compatibility
- Owner/assist: Master (Room 4) authorized the Room 2 assistance and requested integration to main. Room 2 owner remains unchanged.
- Changed: fast-forwarded `assist/room4-skill-expansion` onto main, which includes the skill-catalog EOF syntax repair. `game/shared.py` now exposes the legacy `migrate_save` alias and delegates record persistence to the canonical Room 1 save implementation rather than a stale duplicate wrapper.
- Branch audit: `origin/role1/room-claim` is already merged into main and has no unique commits; retained because it is the active Room 1 claim branch. The Room 4 assist branch is eligible for removal after successful publication. No other remote branches were present after fetch/prune.
- Validation: `py -3.13 -m compileall -q game tests main.py crypt_rush.py` passed; full test suite passed 56/56; `git diff --check` passed. No Android build or device test was run.
- Follow-up: verify normal desktop launch from the updated main checkout.

### 2026-12-13 - Fix field XP gems, volume slider focus, and Watcher Eye attacks
- Room/owner: Room 4 / Marjhun; Master-authorized Room 2 assistance, with Room 2 owner unchanged.
- Changed: `game/rooms/role2_justin_skills/expansion.py` now seeds six blue field XP gems in visible playfield positions and replenishes the sparse pool there, makes base Watcher Eyes sit above the player's head instead of orbiting, and gives them visible projectiles that target nearby enemies. `game/pause_menu.py` removes the large settings-slider selection rectangle and gives hovered/focused volume sliders a clear accent highlight. `tests/test_expansion_field_and_eye.py` covers visible gem placement and Eye projectile firing.
- Validation: full `py -3.14 -m unittest discover -s tests -v` passed 58/58; headless game smoke test confirmed initial gems, Eye bolt/shot visuals, and Eye drawing; `py -3.14 -m compileall -q game` and `git diff --check` passed. No Android/device playtest was performed.
- Follow-up: verify pickup visibility and slider hover appearance on the installed phone build.

### 2026-12-13 - Refine gems, power pickups, pause, and result controls
- Room/owner: Room 4 / Marjhun; continued Master-authorized Room 2 assistance, with Room 2 ownership unchanged.
- Changed: `game/rooms/role2_justin_skills/expansion.py` spawns field gems beyond the camera edge so they enter only as the player explores, replenishes explored areas rather than stopping at the initial spawn cluster, unifies field and enemy gems under the compact faceted style, and scales down Veil/Aegis/Speed/Frenzy/Magnet/Mend pickups. `game/rooms/role4_marjhun_integration/ui.py` updates all XP crystal tiers and draws visible result-screen action buttons. `game/pause_menu.py` makes pause actions narrower, shorter, and semi-transparent. `game/rooms/role4_marjhun_integration/core.py` makes Continue/Exit mouse- and touch-activatable while retaining keyboard shortcuts. Regression tests cover off-screen gem spawn, mobile result actions, and pause button sizing/opacity.
- Validation: full `py -3.14 -m unittest discover -s tests -v` passed 60/60; headless pause/result/gem smoke test, `py -3.14 -m compileall -q game tests`, and `git diff --check` passed. No Android build or device test was performed.
- Follow-up: confirm the smaller crystal and pickup scale and touch targets on the installed phone build.

### 2026-12-13 - Refine Watcher Eye and settings layout
- Room/owner: Room 4 / Marjhun; Master-authorized Room 2 assist continues, without changing Room 2 ownership.
- Changed: `game/rooms/role2_justin_skills/expansion.py` replaces the oversized round Eye with a smaller pixel-art eye and uses swept hit detection for Eye shots so targets take damage instead of fast shots skipping past them. `game/pause_menu.py` moves the SETTINGS heading clear of the panel edge, compacts vertical spacing so toggles and action buttons do not overlap, tones down the selected slider, and makes the settings panel/toggles/buttons less opaque. `tests/test_expansion_field_and_eye.py` verifies Eye shot collision damage; `tests/test_role1_records_settings.py` covers settings heading/layout.
- Validation: full `py -3.14 -m unittest discover -s tests -q` passed 61/61; `py -3.14 -m compileall -q game tests` and `git diff --check` passed. Headless settings rendering was visually inspected. No Android/device test was performed.
- Follow-up: check the updated Eye appearance and settings readability on the installed phone build.

### 2026-12-13 - Compact result actions and replenish exploration gems
- Room/owner: Room 4 / Marjhun; Room 2 gem code edited under Master-authorized Room 2 assistance; Room 2 owner unchanged.
- Changed: `game/rooms/role4_marjhun_integration/core.py` and `ui.py` make result actions compact and translucent, rename the retry action to START AGAIN, and support arrow/WASD focus navigation plus Enter/Space activation. `game/pause_menu.py` adds a subtler focus treatment for these buttons. `game/rooms/role2_justin_skills/expansion.py` increases the sparse ambient XP replenishment cadence, narrows its local count to the player's current route so spawn leftovers do not suppress new gems, and places gems closer beyond the viewport edge. Tests cover keyboard result control and route-based gem replenishment.
- Validation: `py -3.14 -m unittest discover -s tests -q` passed 62/62; `py -3.14 -m compileall -q game tests` and `git diff --check` passed. No Android/device playtest was performed.
- Follow-up: confirm result-button scale and gems encountered while exploring on the installed phone build.

### 2026-12-13 - Align settings and in-run HUD text
- Room/owner: Room 4 / Marjhun.
- Changed: `game/pause_menu.py` adjusts slider track placement and row spacing so each volume label is clear of the previous track. `game/rooms/role4_marjhun_integration/ui.py` moves REVIVE READY to the left side of the status row, separated from KILLS on the right. `tests/test_role1_records_settings.py` adds geometry and HUD-label alignment regressions.
- Validation: full cross-room suite `py -3.14 -m unittest discover -s tests -q` passed 64/64; 90-second headless gameplay smoke completed (88.7 seconds, 73 kills, level 2, 122 enemies) without an exception; settings and gameplay HUD screenshots were rendered and visually inspected; compile and diff checks passed. No Android/device playtest was performed.
- Follow-up: none for desktop layout; verify the same alignment on a phone aspect ratio.

### 2026-12-13 - Apply supplied settings-screen reference
- Room/owner: Room 4 / Marjhun.
- Changed: `game/pause_menu.py` adopts the archive's two-column Audio/Touch + Options layout for landscape, uses a readable single-column stack in portrait, adds live-style switches and confirmation before resetting defaults, and keeps mouse hit targets aligned with every slider, switch, and action. Master/SFX sliders play the configured preview on release. `tests/test_role1_records_settings.py` exercises mouse interaction with all settings controls, reset/back actions, and portrait geometry.
- Validation: full cross-room suite `py -3.14 -m unittest discover -s tests -q` passed 66/66; rendered landscape and portrait settings screens were visually inspected; compile and diff checks passed. No Android/device test was performed.
- Follow-up: confirm interaction and scale on the installed phone build.

### 2026-12-13 - Connect expanded skill icons to card rendering
- Room/owner: Room 4 / Marjhun; icon rendering integration.
- Changed: game/art.py now imports the expanded icon builder from game/skill_icons.py instead of resolving the older limited builder from game/shared.py. Added a Hailstorm ring-volley icon so the super card also has artwork.
- Validation: reviewed the current skill/super IDs against the icon builder; git diff --check passed. Automated tests and in-game rendering were not run.
- Follow-up: inspect level-up cards in the running game on desktop and Android, including all expanded skills and Hailstorm.

### 2026-12-13 - Pace Standard for a 20-minute run and keep Infinity bosses scaling
- Room/owner: Room 3 / Patrick Paton-og; emergency assistant Codex AI (Room 4 / Marjhun), Room 3 owner unchanged. Master requested direct work on `main`; no new branch was created.
- Changed: `game/rooms/role3_patrick_world/data/modes.py` spaces the six Standard bosses at 3:00, 6:00, 9:00, 12:00, 15:00, and 19:00; adds waves/twists through the final minutes; defines a gentler Standard spawn/HP curve and reduced Standard boss HP; and makes Infinity boss HP rise 15% of base per round without a fixed cap. `world.py` enforces boss ordering and a seven-second breather, schedules waves relative to the Ashen world transition to avoid catch-up bursts, and uses the new curves. Added `tests/test_role3_modes.py` for timeline, wave spacing, scaling, and bounds. Updated Room 3 claim/scope and its brief plus `CRYPT_RUSH_CONTEXT.md`.
- Validation: `py -3.14 -m unittest discover -s tests -q` passed 71/71; compileall and `git diff --check` passed. A deterministic full gameplay-loop headless simulation with seed 1 reached Standard victory at 1,239.2 simulated seconds (20:39), after all six bosses, 3,124 kills, level 33. The simulation disabled player damage, held movement still, selected the first level-up choice, and stubbed save writes; it is a pacing/runtime smoke test, not a human balance or device test. A separate 20-minute director simulation confirmed all six scheduled bosses and 16 scripted waves, including late waves.
- Follow-up: playtest on desktop/mobile and tune difficulty around real player movement and upgrade choices. No APK build/device verification performed. Existing claimed/review branches and preserved local stashes were left untouched; this update was made on `main` only.

### 2026-12-13 - Anchor kills HUD and fix mouse hit-testing for modal menus
- Room/owner: Room 4 / Marjhun.
- Changed: `game/rooms/role4_marjhun_integration/ui.py` anchors the KILLS counter to the right screen margin rather than the inset pause-button hitbox. `game/rooms/role4_marjhun_integration/core.py` converts SDL/window pointer coordinates into the responsive logical canvas dimensions before `MenuKit` performs hit-tests, fixing mouse selection/clicks in both Pause and Settings (including slider dragging). `tests/test_role1_records_settings.py` adds regressions for scaled mouse positions, pause actions, settings toggles, and the HUD anchor.
- Validation: `py -3.14 -m unittest discover -s tests -q` passed 73/73; `py -3.14 -m compileall -q game tests` and `git diff --check` passed. No desktop manual playtest or phone/device test performed.
- Follow-up: verify on the user's current desktop/phone window sizes.

### 2026-12-13 - Boss soul reward, denser exploration gems, and title copy
- Room/owner: Room 4 / Marjhun; Master-authorized emergency assistance to Rooms 1, 2, and 3; their owners remain unchanged. User requested all work on `main`; no branch was created.
- Changed: Room 1 `menu.py` replaces the generic title subtitle with “THE DEAD DO NOT REST”. Room 2 `expansion.py` increases sparse field-gem seed/replenishment density, replenishes by the player's local route, and adds the post-boss SOUL SIGIL skill upgrade. Room 3 `world.py` suppresses ordinary waves while a boss is active, skips Standard wave events due during fights, gates spawning during the reward choice, and defers final Standard victory until reward completion. Room 4 `core.py`/`ui.py` adds mouse hover/click/touch selection and keyboard navigation for reward cards and pages. Updated Room 1/2/3 claim-status scopes and `CRYPT_RUSH_CONTEXT.md`; added regression tests.
- Validation: `py -3.14 -m unittest discover -s tests -q` passed 78/78; `py -3.14 -m compileall -q game tests` and `git diff --check` passed. Title and compact reward-screen headless previews were visually inspected. No desktop human playtest or phone/device verification performed.
- Follow-up: verify the boss reward and gem pacing in the user's desktop/mobile build; adjust balance from playtest feedback.
### 2026-12-13 - Create CRYPT RUSH game design document
- Room/owner: Room 4 / Marjhun; documentation update only.
- Changed: `docs/CRYPT_RUSH_GAME_DESIGN_DOCUMENT.md` is a complete, project-specific design document covering concept, design pillars, run flow, combat, current enemy and skill roster, SOUL SIGIL, worlds, bosses, modes, UI/input, art, audio, technical outline, current verification gaps, development priorities, and reference facts. `output/pdf/CRYPT_RUSH_GAME_DESIGN_DOCUMENT.pdf` is the formatted A4 export with a custom cover, contents, tables, running footer, and page numbers. The language is newly written for CRYPT RUSH, using the reference document's approachable, descriptive design-document tone and section structure without reusing its game-specific content.
- Validation: read/extracted all 60 pages of the supplied PDF; checked the design statements against the project context, contracts, role briefs, and current game data. PDF export verified as 20 A4 pages; all expected sections and terms extract from the final PDF. Rendered and visually reviewed cover, contents, preface, game concept, enemies, modes, appendix, and project source pages. No game code changed; no automated game tests were needed.
- Follow-up: revise the doc as game content/device verification changes; do not treat the open mobile and human-playtest items as complete.

### 2026-12-13 - Refocus the game design document on CRYPT RUSH itself
- Room/owner: Room 4 / Marjhun; documentation update only.
- Changed: revised `docs/CRYPT_RUSH_GAME_DESIGN_DOCUMENT.md` to remove repository, source-file, testing, release-status, and development-roadmap material. It now focuses on the game concept, run flow, wizard, combat, all regular enemies, six bosses and their attack identities, skills and rewards, worlds, pacing, visuals, sound, and player-facing interface. Added two galleries made from the game's actual pixel sprites and used a restrained crypt palette (violet, bone, cyan, and limited gold accents). Rebuilt `output/pdf/CRYPT_RUSH_GAME_DESIGN_DOCUMENT.pdf` as a 15-page A4 document with a custom cover and contents page.
- Validation: inspected the supplied 60-page Silent Hill reference for its design-document structure and tone; `pdfinfo` confirms the final PDF is 15 A4 pages; extracted PDF text includes all six boss names, enemy catalogue, SOUL SIGIL, and both worlds, with no technical-outline, project-source, or status sections. Rendered and visually inspected the cover, contents, preface, enemy art, and boss art; fixed a broken image path and table pagination before final export. `git diff --check` passed after staging review. No gameplay code changed.
- Follow-up: revise only the game-facing design as its content evolves; no implementation or device-verification claims are made by this document.
### 2026-12-13 - Give every creature and boss its own illustrated profile
- Room/owner: Room 4 / Marjhun; documentation update only.
- Changed: replaced the two combined creature/boss sheets in `docs/CRYPT_RUSH_GAME_DESIGN_DOCUMENT.md` with 17 individual pixel-sprite portraits. Each of the 11 regular enemies and six bosses now has its own named profile, sprite, and adjacent behavior/counterplay description. Removed the obsolete combined sheets and rebuilt `output/pdf/CRYPT_RUSH_GAME_DESIGN_DOCUMENT.pdf` with compact two-column profile rows so art and descriptions stay together.
- Validation: final PDF is 14 A4 pages; extracted text contains all 17 creature/boss profiles; rendered and visually inspected the creature pages and boss page to confirm individual sprites remain beside their own descriptions and no sprite is stranded across a page break. `git diff --check` passed. No game code changed.
- Follow-up: update individual profiles when creature/boss behavior or art changes.

### 2026-12-13 - Record Room 2 eye-origin emergency assist
- Room/owner: Room 4 / Marjhun; Master-assigned emergency assistance to Room 2; Room 2 owner benenor3nz unchanged.
- Changed: `game/rooms/role2_justin_skills/CLAIM_STATUS.md` records the narrow Watcher Eyes projectile-origin fix. Work remains on `main` in keeping with Master's main-only instruction; no branch was created.
- Validation: `git pull --rebase origin main` was already up to date before the assist record. This lock/log-only update received `git diff --check`; no feature tests run yet.
- Follow-up: implement and test each visible eye firing from its own position.

### 2026-12-13 - Fix Watcher Eyes attack origins
- Room/owner: Room 4 / Marjhun; Master-assigned emergency assistance to Room 2; Room 2 owner benenor3nz unchanged.
- Changed: `game/rooms/role2_justin_skills/expansion.py` now shares visible-eye position calculation between rendering and attack creation. Each base eye bolt originates at its corresponding eye; red laser, purple slash, and amber pulse evolution attacks also use the visible eye position as their source/center.
- Tests: `tests/test_expansion_field_and_eye.py` verifies two eyes fire from their respective rendered coordinates. `py -3.14 -m unittest tests.test_expansion_field_and_eye -v` passed (5 tests); `py -3.14 -m unittest discover -s tests -q` passed (79 tests); `py -3.14 -m compileall -q game tests` and `git diff --check` passed.
- Follow-up: Master should visually playtest the eye attack origins in-game, including mobile sizing; no device playtest was performed here.

### 2026-12-13 - Record Rooms 1, 2, and 3 emergency assist scopes
- Room/owner: Room 4 / Marjhun; Master authorized assistance to claimed Rooms 1, 2, and 3; all original owners unchanged. Main-only requested; no branches created.
- Changed: the three room `CLAIM_STATUS.md` files record narrow scopes: Grimoire layout/scroll, Watcher Eye and Magnetism combat feel, and boss/late-run balance.
- Validation: latest `origin/main` was fetched and was already up to date before recording scopes. `git diff --check` pending; no feature tests run.
- Follow-up: implement the listed fixes, run relevant regression/full suite, and update this entry with results.

### 2026-12-13 - Improve boss patterns, Super Skills, Eye attacks, and Grimoire input
- Room/owner: Room 4 / Marjhun; Master authorized emergency assistance to Rooms 1, 2, and 3; original owners unchanged. Work remained on `main`.
- Changed: Room 1 Grimoire back control no longer collides with its panel, and its list supports mouse-wheel scrolling with a visible scroll thumb. Room 2 Magnetism is reduced to +12%; Watcher Eye fires faster, spiky projectiles, and Purple Eye performs quick multi-cut attacks. HAILSTORM now visibly fires a damaging 16-bolt ring every fourth shot; selecting it consumes MULTI BOLT and RAPID FIRE, reverses their stat bonuses, removes their HUD levels, and excludes those ingredients from future offers. Room 3 bosses have distinct telegraphed patterns including spirals, barrages, crosses, and blooms, with increased signature durability; Standard gains denser later Ashen Depths waves after 15 minutes and the last boss transitions directly to victory without an unusable reward. Updated game context and room briefs to match.
- Validation: `py -3.14 -m unittest discover -s tests -q` passed (86 tests); `py -3.14 -m compileall -q game tests` passed; `git diff --check` passed. Fetched `origin/main`, which matched local HEAD (`7a88a8d`); rebase pull was blocked by this update's unstaged work, so no remote changes were present to integrate. No visual/device playtest performed.
- Follow-up: playtest the boss attack readability/difficulty, HAILSTORM feedback and consumed-skill HUD on desktop/mobile, late-run spawn density, and Grimoire wheel behavior; tune from observed gameplay.

### 2026-12-13 - Build Android debug APK 0.1.7
- Room/owner: Room 4 / Marjhun; Android packaging and configuration.
- Changed: `buildozer.spec` now uses valid Android `sensor` manifest orientation (the previous `all` value failed Android resource linking despite Buildozer's four orientation entries) and version 0.1.7. Built the current `main` source for arm64-v8a and armeabi-v7a; copied the debug APK to `bin/cryptrush-0.1.7-arm64-v8a_armeabi-v7a-debug.apk`.
- Validation: build completed; `aapt dump badging` reports package `com.cryptrush.game.cryptrush`, version 0.1.7, min SDK 24, target SDK 36, and both ABIs. `apksigner verify` passed (v2); `unzip -t` passed; SHA-256 `c04807a938978bf9c5639c3f661f47e7671127886a67d9a79961e82cad76446c`. No Android device was attached, so install/launch and gameplay remain unverified.
- Follow-up: install and test on the target phone (orientation, touch, save persistence, menus, audio, gameplay); package is a debug build, not a Play release.

### 2026-12-13 - Android landscape, startup overlay, touch UI, and render-cost update
- Room/owner: Room 4 / Marjhun; mobile integration and Android packaging on `main`.
- Changed: `buildozer.spec` now launches Android in sensor landscape and bumps the package to 0.1.8. `android/build_android_wsl.sh` reproducibly disables python-for-android's native `Loading...` presplash, retains CRYPT RUSH's own studio intro, and copies only the newest APK while removing stale APKs from `bin/`. `game/rooms/role4_marjhun_integration/core.py` keeps Android rendering on a low-resolution aspect-matched canvas, avoids a per-frame full-screen temporary scale, enables a visible pause control during play, routes finger taps to modal menus, and uses a floating left-thumb stick. `game/rooms/role4_marjhun_integration/ui.py` adds visible/tappable Back controls to browse menus, caches studio splash surfaces, and keeps FPS text clear of the pause button.
- Validation: `py -3.14 -m unittest discover -s tests -q` passed (86 tests); `py -3.14 -m compileall -q game tests` and `git diff --check` passed. Built `bin/cryptrush-0.1.8-arm64-v8a_armeabi-v7a-debug.apk`; `aapt dump badging` confirms version 0.1.8, landscape support, and both ABIs; `apksigner verify` and `unzip -t` passed. The existing port-8000 server returned HTTP 200 for the new APK (24,804,103 bytes). No phone was connected, so orientation behavior, touch ergonomics, and FPS improvement still require on-device testing.
- Follow-up: install the new APK and check landscape startup, tap/drag pause and settings, every Back path, and frame rate during a dense run. Android is currently constrained to sensorLandscape (both landscape rotations; portrait is not enabled in this APK).

### 2026-12-13 - Fix mobile menu gestures, rerolls, Watcher awakening, and late-run difficulty
- Room/owner: Room 4 / Marjhun; emergency assistance within the existing Room 2 eye and Room 3 boss/balance scopes; both room owners unchanged. Work stayed on `main`.
- Changed: `game/rooms/role4_marjhun_integration/core.py` delays non-game touch activation until touch release, ignores Android's synthesized mouse duplicates, provides a per-level free reroll, and applies a low-effects mobile live-enemy cap of 110 while desktop remains 150. `ui.py` cover-crops the studio intro to remove ultra-wide side bars and reuses its title-fade surface. Room 2's `content.py`/`expansion.py` make levels 1–8 add the eight eyes and level 9 open the three-form evolution, with repeated multi-enemy purple cuts and individual hit marks; `skills.py` makes one free reroll visible and clickable. Room 3's `data/bosses.py`, `data/modes.py`, and `world.py` increase Standard boss health/signature scaling, add warned large-orb attacks, increase spiral density and phase-two tempo/summons, apply signature multipliers to Infinity boss HP, and raise Standard spawn pressure after 7:00 to a 6.3/s cap. Updated Room 2/3 briefs and `CRYPT_RUSH_CONTEXT.md` to match.
- Validation: `git pull --rebase origin main` reported already up to date before edits. `py -3.14 -m compileall -q game tests` passed; `py -3.14 -m unittest discover -s tests -q` passed (93 tests), including touch swipe/tap, synthesized mouse suppression, free reroll, level-9 Eye evolution, purple multi-target cuts, late spawn ramp, boss signatures and large orbs; `git diff --check` passed. No physical-phone test or new APK build was performed.
- Follow-up: build/install a fresh Android APK and verify the startup crop, menu gestures, performance in a dense late run, boss difficulty, and Eye evolution on the target phone; adjust balance based on that playtest.

### 2026-12-13 - Build Android debug APK 0.1.9
- Room/owner: Room 4 / Marjhun; packaged the current source for Android.
- Changed: `buildozer.spec` version is 0.1.9; generated `bin/cryptrush-0.1.9-arm64-v8a_armeabi-v7a-debug.apk` for arm64-v8a and armeabi-v7a. Removed older APKs from `bin/`, leaving only this build for phone testing.
- Validation: clean Android debug build completed. `aapt dump badging` reports package `com.cryptrush.game.cryptrush`, version 0.1.9; `apksigner verify` passed (v2); `unzip -t` passed. SHA-256: `9055fe3c4aebab4491b5206d382a2b3387a8f9540bd03dbcef3506282f91e52f`. Local port-8000 server responds HTTP 200 for the APK. No physical-device install/gameplay test was performed.
- Follow-up: install on the phone and verify landscape, touch controls, stability, and performance. This is a debug-signed test APK, not a release-signed production/Play Store build.

### 2026-12-13 - Align Grimoire back control and add mobile swipe scrolling
- Room/owner: Room 4 / Marjhun; Master-authorized Room 1 assistance, owner unchanged.
- Changed: `game/rooms/role4_marjhun_integration/core.py` keeps the top-left Back button above (not overlapping) the tab row and translates vertical finger drags in the Grimoire skill list into scroll steps. `game/rooms/role1_onnillou_meta/menu.py` removes a duplicate Back label; `tests/test_role1_records_settings.py` covers header clearance and finger-scroll behavior; Room 1 assistance scope recorded in its claim status. Android `buildozer.spec` version is 0.1.10 and the updated debug APK is in `bin/`.
- Validation: targeted menu/settings suite passed (30 tests); full suite passed (95 tests); compileall and diff-check passed. A 320x180 Grimoire screenshot was visually inspected. APK 0.1.10 for arm64-v8a and armeabi-v7a built successfully; `aapt` reports version 0.1.10, `apksigner verify` (v2) and `unzip -t` passed. Port 8000 returns HTTP 200. SHA-256: `6966a248d50d8f61ad5fcfe6b2190796add0193547fe6f669e48d430d15680a7`. No physical-device test.
- Follow-up: install APK 0.1.10 and test the Grimoire back button and finger-drag scrolling on phone.

### 2026-12-13 - Build Windows x64 portable package
- Room/owner: Room 4 / Marjhun; packaged the current `main` source for Windows desktop.
- Changed: generated `output/windows/dist/CRYPT_RUSH/` as a PyInstaller 6.21.0 onedir GUI build with bundled pygame-ce/SDL runtime and `game/data/somehow_studios.jpg`; added a portable-build README and created `output/windows/CRYPT_RUSH-Windows-x64.zip`. Generated build artifacts are local and not committed.
- Validation: `git pull --rebase origin main` was already up to date; `py -3.13 -m unittest discover -s tests -q` passed (95 tests); `py -3.13 -m compileall -q game tests` and `git diff --check` passed. The packaged executable remained alive for a 4-second SDL dummy-driver startup smoke test; the image data was present and the ZIP extracted with its executable intact. No physical Windows-machine compatibility test was done. No project-owned trusted Authenticode signing certificate is available, so this is an unsigned portable build and not a signed submission/release binary.
- Follow-up: obtain the publisher's trusted code-signing certificate and sign the EXE for a trusted submission; test the package on a clean Windows machine.

### 2026-12-13 - Produce single-file Windows submission build
- Room/owner: Room 4 / Marjhun; created a standalone executable from current `main` for easier sharing.
- Changed: generated `output/windows/CRYPT_RUSH-Submission.exe` with PyInstaller 6.21.0 one-file/windowed mode, bundling pygame-ce, SDL and the studio intro image. Its packaged runtime hook places persistent save data under `%LOCALAPPDATA%\CRYPT RUSH` rather than the temporary one-file extraction folder. Build artifacts remain local and uncommitted.
- Validation: pulled `origin main` before the build (already up to date); the EXE remained alive for an 8-second SDL dummy-driver startup smoke test. SHA-256: `06F2648C1C14177F9AD8C8D94C89AE99A3DBD94CE529B4314B0BD03CAD6466B5`. Windows Authenticode reports `NotSigned`; this is a standalone unsigned build, not a trusted signed release. No physical clean-machine test was performed.
- Follow-up: sign with the publisher's trusted certificate when available and test on a separate Windows computer.

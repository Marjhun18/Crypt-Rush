# CRYPT RUSH — Project and Game Overview

## Scope and evidence

This report describes the implementation in the current checkout. Runtime code and configuration are treated as the primary evidence; older handoff notes and role briefs are used as context and called out where they no longer match the code. No game files were changed during inspection. This report is the only requested project addition.

Labels used below:

- **Confirmed** means directly supported by current source or configuration.
- **Not confirmed** means the project does not establish the fact, or it needs a build/device/human check.
- **Planned** means described as future work in project documentation but not present as an implemented feature.

## 1. Game overview

| Topic | Current finding |
| --- | --- |
| Official title | **CRYPT RUSH**. It appears in the title screen, window caption, and Android application title. See game/rooms/role1_onnillou_meta/menu.py, game/rooms/role4_marjhun_integration/core.py, and buildozer.spec. |
| Genre | A 16-bit-style survival roguelite. The title screen itself says “A 16-BIT SURVIVAL ROGUELITE.” |
| Concept | The player moves through an endless-looking crypt arena while the character automatically fires at nearby enemies. Defeated enemies and other sources provide XP; level-ups offer combat choices. Runs escalate through enemy waves and boss fights. |
| Premise | **Confirmed at the gameplay level:** survive hostile waves, defeat the bosses in Standard mode, and continue in Infinity mode after unlocking it. The playable avatar is represented in code and save data as the wizard. |
| Narrative | **Not confirmed:** there is no authored plot, dialogue, quest text, or character biography in the inspected implementation. “The crypt,” “Ashen Depths,” the lich, and the monster names establish a fantasy setting, but a fuller story should be supplied by the developer if one exists. |
| Target audience | **Not confirmed:** no age rating, audience profile, accessibility target, or market positioning is defined in the inspected project. The short-run arcade structure may suggest casual action play, but that is an interpretation rather than a project fact. |
| Platforms | **Confirmed in code/configuration:** desktop windowed/resizable play and Android packaging are implemented or configured. Android runtime support is coded for fullscreen and touch. **Not confirmed:** successful current APK build, device compatibility, release readiness, or iOS support. |

## 2. Story and world

### Confirmed setting and sequence

The Standard mode data defines two regions:

1. **THE CRYPT** opens the run. Its enemy pool includes bats, skeletons, oozes, bone splitters/fragments, and spitters. The Lich, Bone Warden, and Crypt Matriarch are its bosses.
2. **ASHEN DEPTHS** begins after the third Standard boss. It uses a later enemy pool containing Wraiths, Crypt Hounds, Ember Adepts, Mire Wisps, and Cinder Husks. The Ash Colossus, Mire Matron, and Rift Stalker follow.

The full Standard boss order is **Lich → Bone Warden → Crypt Matriarch → Ash Colossus → Mire Matron → Rift Stalker**. Defeating the Rift Stalker ends the Standard run in victory. These rules and names come from game/rooms/role3_patrick_world/data/modes.py and game/rooms/role3_patrick_world/data/bosses.py.

The world is a scrolling arena around the player, not a set of authored tile maps. game/rooms/role4_marjhun_integration/ui.py draws a procedurally varied crypt floor and tombstones from coordinate hashes. The region transition changes the enemy roster, scaling, and banner. The inspected renderer does not show a second distinct Ashen Depths tileset or a navigable landmark map.

### Characters and roles

- **Player / wizard:** the only playable character represented by current gameplay. The save defaults include wizard as an unlocked character, but no character-selection screen or alternate playable character implementation was found.
- **Enemies:** pursue, weave, keep distance, charge, shoot, heal, or explode depending on enemy type.
- **Bosses:** six named encounters with health phases, attack patterns, and, for the configured fights, summoned enemies. Phase two begins below 50% health in the current boss tables.
- **NPCs and story characters:** none were found.

### Narrative gaps

The code does not explain why the wizard entered the crypt, what the Ashen Depths are, what the bosses want, or what happens after victory. The result screen says the crypt claims the player after defeat and that the Lich is dust after a win, but this is presentation text rather than a developed story.

## 3. Gameplay

### Objectives and loop

The primary loop is:

1. Choose Standard or unlocked Infinity from the mode screen.
2. Move around the arena while the character automatically targets and fires at nearby enemies.
3. Avoid contact damage, enemy projectiles, boss attacks, and timed hazards.
4. Defeat enemies, gather XP gems and occasional healing, and choose upgrades at each level-up.
5. Defeat bosses or survive as long as possible; completion records results and awards gold.
6. Spend gold on permanent upgrades and start another run.

Standard has a finite boss sequence and ends with the Rift Stalker. Infinity is unlocked after a Standard victory; it continues the current Standard victory run from the victory screen, and can also be selected from the mode screen once unlocked. Infinity has one-minute rounds, twists every third round, and a boss every fifth round, with bounded enemy scaling. These settings are in game/rooms/role3_patrick_world/data/modes.py and the flow is in game/rooms/role3_patrick_world/world.py.

### Controls

| Action | Keyboard | Touch / pointer |
| --- | --- | --- |
| Move | WASD or arrow keys | Drag the virtual joystick on the left side of the playfield. |
| Pause / resume | P or Escape; Escape/Back resumes from the pause overlay | Tap the top-right pause control; Android back is handled by the pause menu. |
| Navigate menus | Arrow/WASD keys, Enter/Space | Menu rows, cards, buttons, tabs, and sliders respond to touch/mouse where implemented. |
| Choose level-up card | Left/right or up/down, Enter/Space, or number keys 1–3 | Tap a card. |
| Reroll level-up choices | R when rerolls remain | The level-up screen provides a reroll area/button. |
| Mute | M | No dedicated on-screen mute control was found. |
| Fullscreen toggle | F11 on desktop | Android starts fullscreen. |

The character attacks automatically; there is no separate basic-attack input. No mouse aiming or gamepad control was found. Core input handling is in game/rooms/role4_marjhun_integration/core.py.

### Combat, progression, and rewards

- The player begins with 100 HP before meta bonuses, moves at a base speed of 68 game units per second, and fires bolts automatically. Main combat attributes are defined in game/entities.py.
- The standard bolt targets a nearby enemy, with bosses weighted as higher-priority targets. The player can acquire multi-shot, piercing, critical chance, orbit blades, shockwaves, and other skills.
- XP and healing drops are collected by approaching them; a magnet stat affects gem attraction. XP thresholds increase with level.
- Standard enemy XP drops are chance-based and adjusted by enemy tier and the number of living enemies; bosses always drop an XP gem. The current implementation also seeds a sparse route-based field of XP gems.
- Each level-up normally offers three skill/heal/super choices. During the first four player levels, if the player has not acquired a group-clearing weapon, the offer logic forces one of Multi Bolt, Piercing, Orbit Blades, or Shockwave. After three consecutive non-weapon picks, it forces a weapon offer when available. See game/rooms/role2_justin_skills/skills.py.
- Permanent shop upgrades are Vigor (health), Might (damage), Haste (movement), Greed (XP), Luck (rerolls), and Second Life (one revive with an area blast). Costs and caps are in game/rooms/role1_onnillou_meta/content.py.
- Run completion awards gold and updates mode records. Standard gold is based on kills and duration, with a victory bonus; Infinity gold is based on kills and round reached. Exact calculations are in game/rooms/role3_patrick_world/world.py.

### Challenges and end conditions

Enemies can contact-damage the player; ranged enemies and bosses fire projectiles. Timed swarm/ring events and temporary rounds modify the threat. Later Standard phases scale enemy health/speed and change the pool. Infinity raises pressure over time but clamps its stated multipliers.

When HP reaches zero, the player can use the purchased once-per-run revive if available. Otherwise a death sequence leads to game over. The player can also give up from pause. A Standard victory occurs after the final boss; Infinity has no normal victory condition and ends when the player dies or gives up. The standard boss timeline still contains a first Lich event at 240 seconds, followed by the remaining sequence after each boss is defeated.

## 4. Major implemented features and interactions

### Combat and skill progression

The project currently defines **21 skills** in game/rooms/role2_justin_skills/content.py:

- Core bolt upgrades: Power Bolt, Rapid Fire, Multi Bolt, Piercing.
- Movement/survival/collection upgrades: Swift Boots, Magnetism, Vitality, Regen, Lucky Star, Rune Ward, Soul Siphon, Scavenger, Last Stand.
- Area and special attacks: Orbit Blades, Shockwave, Arc Spark, Frost Nova, Meteor Mark, Echo Shot, Watcher Eyes, ERROR 404.

The first eleven upgrade a stat or existing weapon system; expansion skills add dedicated behaviors in game/rooms/role2_justin_skills/expansion.py. Examples include chain lightning, a slowing/damaging frost pulse, meteor marking and detonation, a chance to repeat a bolt, a protective ward, kill-based healing, low-health survival effects, and an eye projectile attack. Watcher Eyes force one of three evolutions at level eight: Red Eye laser, Rift Eye slash, or Dread Eye knockback pulse.

Skills alter the same player stats and combat state used by the basic weapons. Enemy health, damage, and scaling affect how much these skills accomplish. XP, rerolls, healing, meta bonuses, and temporary pickups therefore interact with survival and damage output.

One super is present: **Hailstorm**, which becomes eligible at player level 8 after Multi Bolt 3 and Rapid Fire 3. Its data declares a full-ring volley hook. However, the active package has no Game.emit dispatcher or registered Hailstorm handler, and the current super selection path only records it in player.upg/collection. Therefore the catalog/card/requirements are implemented, but its advertised combat effect is **not confirmed as implemented**.

### Enemies, bosses, events, and modes

There are eleven regular enemy types plus the Lich-compatible base boss entity: Bat, Skeleton, Ooze, Bone Splitter, Bone Fragment, Spitter, Wraith, Crypt Hound, Ember Adept, Mire Wisp, Cinder Husk, and the generic boss entity. Their stats, tags, spawn times/caps, and behavior parameters live in game/rooms/role3_patrick_world/data/enemies.py. Special behaviors include bone splitting, ranged attacks, charging, healing other enemies, and an exploding husk.

The six bosses are Lich, Bone Warden, Crypt Matriarch, Ash Colossus, Mire Matron, and Rift Stalker. Each has phase data and patterns such as radial/aimed volleys, bone barrages, silk fans, cinder waves, mire sprays, rift crosses, and charges. The world system draws telegraphs, manages bullets, and queues Infinity bosses.

Standard scripted events include a bat swarm, skeleton ring, additional bat lines, a mixed skeleton/ooze ring, Fast Round and Armored Round twists, and the 240-second Lich arrival. Twist definitions include faster enemies, denser/lower-HP swarms, and armored enemies. Infinity cycles those twists and periodically queues bosses.

### Pickups, effects, and audio

World pickups are Veil (temporary invulnerability), Aegis (one hit block), Haste (temporary speed), Frenzy (temporary damage), Magnet (temporary pickup range), and Mend (healing). Sparse field XP gems complement enemy drops. Effects include projectiles, telegraphs, hit flashes, particles, floating damage text, screen shake, freeze frames, banners, and boss health bars.

Art and sound effects are primarily generated by Python code. game/art.py builds pixel sprites, tiles, shadows, icons, and overlays; game/skill_icons.py builds skill icons. game/audio.py synthesizes sound effects and two looping chiptune arrangements (calm and boss) using pygame mixer. No standalone music or sound-effect files were found.

## 5. Game content inventory

| Category | Confirmed content |
| --- | --- |
| Playable character | One wizard avatar. No alternate character implementation or character selection was found. |
| Regular enemies | Bat, Skeleton, Ooze, Bone Splitter, Bone Fragment, Spitter, Wraith, Crypt Hound, Ember Adept, Mire Wisp, Cinder Husk. |
| Bosses | The Lich, Bone Warden, Crypt Matriarch, Ash Colossus, Mire Matron, Rift Stalker. |
| XP/health collectibles | Enemy XP crystals, boss XP crystal, occasional healing gem, sparse field XP crystals. |
| Temporary items | Veil, Aegis, Haste, Frenzy, Magnet, Mend. |
| Permanent equipment | None as a separate inventory/equipment system. Shop upgrades modify persistent player stats or run allowances. |
| Environments | THE CRYPT and ASHEN DEPTHS as named Standard stages; one procedurally varied scrolling crypt-floor presentation is confirmed. Infinity reuses the combat world and scales rounds. |
| Visual effects | Pixel sprites with simple frame changes, generated skill icons, projectiles, attack telegraphs, flashes, screen shake, shockwaves, pickups, particles, and text. No externally authored animation files were found. |

Enemy discovery and boss defeats are stored for collection tracking. The Grimoire lists skill/super entries and their states; the code tracks seen/maxed skills, discovered supers, seen enemies, and defeated bosses.

## 6. User interface

- **Splash:** displays the supplied Somehow Studios JPEG for a short transition.
- **Title:** animated CRYPT RUSH wordmark, moving bats, wizard avatar, six entries (Start, Upgrades, Grimoire, Records, Settings, Quit), and a gold/record summary. It shows keyboard or touch hints.
- **Mode select:** Standard and Infinity; Infinity is locked until at least one Standard win.
- **In-run HUD:** HP bar/value, level, elapsed timer, kills, optional FPS, revive-ready hint, XP bar, skill badges, active twist label, boss health/name, mobile joystick, and pause button.
- **Level-up:** three selectable cards, card descriptions and levels, super/evolution styling, and reroll affordance. Watcher Eyes level eight substitutes an evolution choice.
- **Pause:** run stats, Continue, Settings, Give Up, and a confirmation path before ending the run. Implemented by game/pause_menu.py.
- **Settings:** modal, responsive pause-menu system with audio and touch controls, switches/options, and reset confirmation. Current setting data includes master/music/SFX volume, joystick size, FPS display, low effects, screen shake, and flash. The Settings overlay can open from title or pause.
- **Upgrades shop:** gold count, six permanent upgrades, current level/cost, and description.
- **Grimoire:** Skills and Supers tabs, entry status, details, and requirements.
- **Records:** run count, wins/defeats, Standard score/time/kills/fastest win, Infinity score/round, and held gold.
- **Result:** victory or defeat summary with duration, kills, level, earned/held gold, and actions. A Standard victory offers Continue Infinity; other result flows offer Start Again and Exit.

## 7. Technical implementation

### Language, engine, dependencies

- Python source using **pygame** APIs for windowing, events, drawing, timing, and audio. Several older project docs call this pygame-ce, while buildozer.spec currently declares the package requirement as pygame. The repository does not provide a pinned desktop dependency file or an independently verified installed runtime version.
- Android packaging uses Buildozer and python-for-android with the SDL2 bootstrap, configured in buildozer.spec.
- Main supporting modules use Python standard-library modules such as math, random, json, os, copy, array, and textwrap.

### Architecture and main files

- **Entry point:** main.py imports game.main and starts it. crypt_rush.py remains a compatibility entry point that imports Game/main; it is no longer the main implementation.
- **Composition:** game/__init__.py combines feature mixins into Game. Core/UI and feature responsibilities are divided into the four room packages.
- **Room 1:** game/rooms/role1_onnillou_meta/menu.py and content.py implement title/meta menus and shop data; save.py validates, migrates, reads, and writes progress.
- **Room 2:** game/rooms/role2_justin_skills/content.py holds skill/super tables; skills.py handles offers and baseline weapon upgrades; expansion.py implements newer skills, evolutions, field gems, and pickups.
- **Room 3:** game/rooms/role3_patrick_world/data/ holds enemy, boss, and mode tables; enemy.py creates enemy entities; world.py owns run setup, spawn director, combat events, progression, records, and enemy AI.
- **Room 4:** game/rooms/role4_marjhun_integration/core.py owns initialization, main loop, input, display scaling, settings wiring, and state routing; ui.py renders gameplay and screens.
- **Shared runtime:** game/shared.py contains rendering helpers, constants, legacy save exports, and sprite-row data; game/entities.py defines Player, Bolt, and Gem; game/art.py and game/audio.py generate art/audio; game/pause_menu.py implements pause/settings modals.

### Rendering and input

The nominal logical canvas is 320×180 with a scale factor of four. The display uses pygame.SCALED; desktop is resizable and Android is fullscreen. The code adjusts logical canvas dimensions to the actual window aspect ratio and redraws module dimensions on resize. It then scales that canvas to the window. This is more responsive than the older documentation’s fixed 320×180 letterbox description; behavior on physical devices remains unverified.

The core loop caps frame delta at 0.05 seconds and performs event handling, update, draw, and presentation. The camera follows the player. The floor is generated deterministically from tile coordinates; sprites are drawn around world coordinates and enemies are y-sorted around the player. Keyboard, mouse, SDL finger events, touch joystick, menu taps, and pause controls are handled. No gamepad/action-remapping system was found.

### Saves and data

game/rooms/role1_onnillou_meta/save.py defines save version 2, defaults, validation, migration, backups for corrupt/legacy data, and atomic writes through a temporary file plus replacement. It tracks gold, run records, meta levels, unlocks, collection discoveries, and settings. Older flat Standard record fields remain accessible through the SaveData compatibility wrapper. Android save resolution uses an app-private environment path when available; desktop resolution prefers an existing project save and otherwise tries a pygame preference directory/OS config fallback.

crypt_rush_save.json is present in the workspace as a local runtime save. It is user progress data, not a content definition or clean sample save; documentation and packaging should not treat its progress values as canonical game rules.

### Asset management

Most art, icons, and audio are code-generated at initialization. The two external image files found are android/icon.png and game/data/somehow_studios.jpg. buildozer.spec includes Python and common image extensions, excludes Git/build/cache folders, and points to the Android icon. No separate font, sprite sheet, music, or sound-effect files were found.

## 8. Platform and build status

### Desktop

The runtime has a resizable desktop window and F11 fullscreen toggle. A source launch is provided by main.py. The current project does not declare a pinned desktop Python/Pygame installation command in a requirements file. The game may use a pre-existing local save file or OS preference storage depending on environment.

### Android

buildozer.spec identifies the app as Crypt Rush, package com.cryptrush.game, version 0.1.2; it specifies Python/Pygame requirements, SDL2, fullscreen, all orientations, minimum API 24, target API 36, and ARM64/ARMv7 architectures. The local current spec also has p4a.branch=develop and android.ndk=29. These two settings are local uncommitted changes visible at inspection time and were not changed by this task.

android/README.md gives the basic Linux/WSL command: buildozer android debug, from a project path without spaces. android/build_android_wsl.sh automates copying the source into the WSL home directory, initializing python-for-android, pinning its Python recipes to 3.10.19, adding a p4a source directory, cleaning, building the debug APK, and copying the result into bin/. This script was inspected but not run. The repository also contains android/build_android_wsl.sh.backup and buildozer.spec.backup; their existence does not prove a successful build.

**Build status:** configuration and scripts exist. No current APK artifact, successful build in this inspection, installation, or Android device verification was confirmed. The README itself says touch, menus, save persistence, audio, pause/resume, and aspect behavior require real-phone verification. The spec sets orientation to all and runtime accepts portrait/landscape, while an adjacent old comment says “Force landscape”; this is inconsistent documentation/config commentary.

### Other platforms and compatibility

iOS packaging is not configured. Desktop compatibility beyond the current Windows checkout was not tested. Android toolchain compatibility depends on external Buildozer/python-for-android recipes and the current local spec pins; that combination needs an actual clean build to verify.

## 9. Development status

| Status | Features |
| --- | --- |
| **Implemented in source** | Title/menu navigation; Standard and Infinity mode flow; player movement and automatic fire; 21 skill definitions and skill offer system; boss/enemy combat and two named regions; six boss definitions; level-ups, rerolls, meta shop, revive; XP/heal drops and temporary pickups; Grimoire, records, settings, pause and result screens; v2 save/migration/atomic persistence; enemy/boss discovery; procedural visuals and synthesized audio; Android build configuration and build script. “Implemented” describes code presence, not current device/build validation. |
| **Partially implemented** | Hailstorm has eligibility/card/save metadata but no active runtime hook dispatcher/handler for its advertised ring volley. Android orientation/build setup exists but actual compatibility has not been verified. |
| **Experimental** | No feature is explicitly labeled experimental in the inspected source or configuration. The expansion skill set is present in code; its balance and phone behavior need playtesting before calling it release-ready. |
| **Planned in project docs** | Gamepad support, richer how-to-play guidance, further content/evolutions, Android performance validation, mobile spike/build verification, and possible iOS work are described in older role roadmaps/handoff docs. These are plans, not confirmed current features. |
| **Unknown / needs verification** | Formal narrative, target audience, age rating, human balance/difficulty, desktop audio quality, actual Android build/startup/performance/input/save behavior, iOS support, release signing/distribution, and any store/release status. |

### Existing checks and documentation caveats

The repository contains six test modules: save, records/settings, Grimoire, skill offers, Infinity persistence, and expansion behavior. The latest inspected AI_UPDATE_LOG entry reports 66 automated tests passing, plus selected headless/render checks, but no Android/device test. Tests were not rerun for this report. Older CRYPT_RUSH_CONTEXT.md, 00_SHARED_CONTRACT.md, and room briefs contain historical statements that the game is one file, has a single four-minute Lich finale, or is keyboard-only. Those descriptions conflict with the current modular source, multi-boss Standard sequence, touch controls, and Infinity mode. The implementation should be used for current behavior.

## 10. Documentation materials to prepare

### Prioritized capture and design list

1. **Current gameplay screenshots:** title, mode select (Infinity locked/unlocked), live HUD, a level-up card set, pause, settings in landscape and portrait, Grimoire, shop, records, one regional transition, each distinct enemy/boss, and victory/defeat/Infinity result.
2. **Short annotated gameplay capture:** show auto-fire, early group-clear upgrade, XP collection/level-up, a regular enemy telegraph, boss phase, and result-to-Infinity continuation. Capture desktop and a real Android device only after device verification.
3. **Character/enemy/boss reference sheets:** wizard turnaround and animation frames; each of the eleven regular enemies with silhouette, size, stats, behavior cue, and region; six boss sheets with both phases, attacks, telegraphs, and summons. Current sprite references can be extracted from code-generated runtime renders.
4. **Environment illustration:** THE CRYPT and ASHEN DEPTHS mood boards or painted scenes, clearly marked as proposed art unless the developer confirms them as canonical. Also capture the current procedural tile field so documentation distinguishes actual game visuals from concept art.
5. **UI reference sheet:** logical 320×180 layout, touch-target measurements, menu/state map, HUD labels, skill card variants, Grimoire status styles, Settings switches/sliders, portrait and landscape layouts.
6. **System architecture diagram:** main.py → Game facade/mixins → room modules → shared entities/art/audio/save/data tables; mark update ownership and the currently missing Hailstorm hook path.
7. **Gameplay flowchart and activity diagram:** title → mode → run → combat/XP → level-up → boss transitions → victory/defeat → records/gold → shop/retry; include Infinity unlock and continuation.
8. **Use case diagram:** player actions for starting runs, selecting skills, collecting resources, changing settings, inspecting records/Grimoire, pausing, continuing Infinity, and quitting.
9. **Data/save documentation:** v2 schema, migration path, record definitions, unlock/discovery semantics, save locations for desktop and Android, backup/restore examples using a synthetic save rather than a developer’s local save.
10. **Test-case matrix:** keyboard and touch navigation per screen; early forced group weapon offer; skill max level and Hailstorm behavior; enemy AI/telegraphs; six-boss Standard progression; Infinity unlock, rounds, score and records; death/revive/give-up; legacy/corrupt saves; settings persistence; portrait/landscape; Android lifecycle and performance.
11. **Build/release record:** verified host/toolchain versions, clean APK build command, install/device matrix, screenshots, known issues, signing/release procedure. Do not label a release build verified until built and installed.
12. **Story and audience brief:** developer confirmation of wizard identity, motivation, world history, intended audience/age rating, tone, and what is canon versus placeholder. These cannot be recovered from the current implementation.

## Inspected files and assets

The following files were examined directly or searched for implementation declarations/behavior. A file listed as a test inventory was checked for its role/name and selected source was read; tests were not executed for this report.

### Entry points, shared runtime, and assets

- main.py
- crypt_rush.py
- game/__init__.py
- game/shared.py
- game/entities.py
- game/art.py
- game/audio.py
- game/skill_icons.py
- game/pause_menu.py
- game/data/somehow_studios.jpg
- android/icon.png

### Room 1 — menus, progression, persistence

- game/rooms/role1_onnillou_meta/content.py
- game/rooms/role1_onnillou_meta/menu.py
- game/rooms/role1_onnillou_meta/save.py
- game/rooms/role1_onnillou_meta/ROLE1_META_PROGRESSION_MENUS.md
- game/rooms/role1_onnillou_meta/CLAIM_STATUS.md

### Room 2 — skills and upgrades

- game/rooms/role2_justin_skills/content.py
- game/rooms/role2_justin_skills/skills.py
- game/rooms/role2_justin_skills/supers.py
- game/rooms/role2_justin_skills/expansion.py
- game/rooms/role2_justin_skills/ROLE2_SKILLS_SUPER_KILLS.md
- tests/test_role2_skills.py

### Room 3 — enemies and world

- game/rooms/role3_patrick_world/content.py
- game/rooms/role3_patrick_world/enemy.py
- game/rooms/role3_patrick_world/world.py
- game/rooms/role3_patrick_world/data/__init__.py
- game/rooms/role3_patrick_world/data/enemies.py
- game/rooms/role3_patrick_world/data/bosses.py
- game/rooms/role3_patrick_world/data/modes.py
- game/rooms/role3_patrick_world/ROLE3_ENEMIES_BOSSES_MODES.md

### Room 4 — integration, interface, Android

- game/rooms/role4_marjhun_integration/core.py
- game/rooms/role4_marjhun_integration/ui.py
- game/rooms/role4_marjhun_integration/ROLE4_INTEGRATION_DIRECTION.md
- game/rooms/role4_marjhun_integration/CLAIM_STATUS.md
- buildozer.spec
- buildozer.spec.backup
- android/README.md
- android/build_android_wsl.sh
- android/build_android_wsl.sh.backup

### Existing documentation and tests

- AGENTS.md (the repository instructions were supplied in the user request and used as constraints; game facts were not inferred from them)
- CRYPT_RUSH_CONTEXT.md
- 00_SHARED_CONTRACT.md
- ROOM_CLAIMS.md
- AI_UPDATE_LOG.md (latest entries)
- game/README.md
- game/rooms/README.md
- tests/test_role1_save.py
- tests/test_role1_records_settings.py (test inventory and selected assertions)
- tests/test_role1_grimoire.py (test inventory and selected assertions)
- tests/test_infinity_persistence.py (test inventory and selected assertions)
- tests/test_expansion_field_and_eye.py (test inventory and selected assertions)
- crypt_rush_save.json (schema/file presence only; local progress is not reproduced here)

### Files present but not reviewed as game-design evidence

Room-specific SYSTEM_PROMPT.md files and package __init__.py files other than game/__init__.py were present in the repository inventory but were not used as evidence for player-facing behavior. The local .venv, Git internals, caches, and generated build directories were not inspected. No external art/audio/font files beyond the two images listed above appeared in the project file inventory.

## Missing information requiring developer input

1. Is there a planned story, wizard identity/name, motivation, or lore for the Crypt and Ashen Depths?
2. Who is the intended audience, and is there an age/content rating target?
3. Are THE CRYPT and ASHEN DEPTHS intended as visually distinct places, or are their current different names/enemy pools sufficient for this version?
4. Is Hailstorm meant to be a working super now? Its current data promises an effect that the runtime does not dispatch.
5. Which desktop operating systems and Python/Pygame versions are supported?
6. Has the current Android build ever been built and tested on a device? If so, record device, Android version, APK artifact, and results.
7. Are any characters, items, maps, modes, or story elements intentionally planned but not represented in code?
8. What distribution target is intended: class/demo delivery, direct APK, or an app store? No release or signing state is established by this checkout.

## Closing summary

**Overall explanation:** CRYPT RUSH is a pixel-styled, top-down survival roguelite in which a wizard moves through escalating enemy waves while automatically firing. Players collect XP, choose combat upgrades, earn permanent gold upgrades, and fight a six-boss Standard sequence across the Crypt and Ashen Depths. A Standard win unlocks endless Infinity runs.

**Current status:** The desktop game and Android packaging path are present in source/configuration. Automated tests exist and the latest inspected update log reports them passing, but this inspection did not run tests or an APK build. Android device behavior, final balance, formal story, target audience, and Hailstorm’s advertised effect remain unverified or incomplete.

**Most important features:** automatic combat and 21 skills; early group-weapon offer protection; multi-stage Standard mode and six bosses; unlockable Infinity mode; persistent meta progression and records; Grimoire discovery tracking; touch-capable responsive menus; procedural pixel art and synthesized chiptune audio.

**Next documentation priorities:** capture real gameplay and every major screen; make character/enemy/boss reference sheets; diagram game architecture and the full Standard/Infinity flow; create a verified Android build/device record; then have the developer define story, audience, and Hailstorm expectations.

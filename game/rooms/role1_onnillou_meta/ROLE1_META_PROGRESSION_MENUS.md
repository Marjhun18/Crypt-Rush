---
name: crypt-rush-role1-meta-menus
description: Instructions for the developer (and their AI) who owns CRYPT RUSH meta progression, menus, upgrade shop, skills collection, unlocks, save data and screen navigation. Use when working on title/menu/shop/collection/settings screens, the save file, or unlock rules.
---

# ROLE 1: Meta Progression & Menus

**AI startup:** Read this room's `SYSTEM_PROMPT.md` first, then follow its required project-context and update-log instructions.

Read `../../../00_SHARED_CONTRACT.md` and `../../../CRYPT_RUSH_CONTEXT.md` first.

## 1. Your mission
Everything the player does **outside** a run, and everything that is **remembered** between runs:
- Main menu and navigation between screens
- Upgrade shop (permanent upgrades bought with gold)
- **Skills collection** (a "skill book" listing every skill and super skill, locked or unlocked)
- Unlock rules (what is available when)
- Save data (format, migration, safety)
- Settings, records/stats, mode select entry point

You do NOT design in-run skill effects (Role 2) or enemies/bosses/modes rules (Role 3). You display and persist their data.

## 2. What exists today (in `crypt_rush.py`)
- States: `title`, `shop`, plus `play`, `levelup`, `pause`, `gameover`, `victory`. Navigation is `Game.set_state(name)`.
- Title menu: 3 items (MODES, UPGRADES, QUIT). The Modes screen offers Standard and Infinity; Infinity stays locked until the first Standard win. Keyboard and touch both select a mode.
- Shop: `META` list of 6 permanent upgrades (`vigor, might, haste, greed, reroll, revive`), `buy_meta(i)`, drawn by `draw_shop`.
- Save: `load_save()` / `write_save()` with `DEFAULT_SAVE` = `gold, best_time, best_kills, wins, runs, fastest_win, meta{}`. **No version field.** Save path is script-relative (`SAVE_PATH`), which will NOT work inside a mobile app.
- Text: custom 3x5 font via `draw_text(...)`. `draw_bar`. Menus have no touch/mouse support.

## 3. Deliverables (in build order)

### 3.1 Save v2 + migration (FIRST, everyone depends on it)
- Implement the schema in `00_SHARED_CONTRACT.md` 5.1 in `save.py`.
- `migrate(raw) -> data`: v1 (no `version`) -> v2. Map `best_time/best_kills/wins/fastest_win` into `records.standard`; keep `gold` and `meta`; add defaults for everything else. Preserve unknown keys.
- **Path:** resolve a user-data directory (desktop: OS user dir; mobile: the app's writable directory, e.g. via `pygame.system.get_pref_path(org, app)` if available in pygame-ce, else environment-specific fallback). Keep a fallback to the script folder.
- Helpers other roles call (keep the names stable): `save.load()`, `save.write(data)`, `save.record_run(data, mode, result)`, `save.mark_skill_seen(data, id)`, `save.mark_skill_maxed(data, id)`, `save.discover_super(data, id)`, `save.mark_enemy_seen(data, id)`, `save.is_unlocked(data, kind, id)`, `save.unlock(data, kind, id)`.
- Test: corrupted file, wrong types, missing keys, v1 file, read-only folder (must not crash), power-loss simulation (`.tmp` leftover).

**Implemented V2 API**
- `game/rooms/role1_onnillou_meta/save.py` owns `migrate`, `load`, `write`,
  `validate_save`, `record_run`, collection markers, unlock helpers, and
  `is_unlocked`.
- Shared compatibility imports remain in `game/shared.py` as `load_save`,
  `write_save`, `DEFAULT_SAVE`, and `SAVE_VERSION`.
- `SaveData` preserves the V2 structure while exposing legacy record aliases
  (`best_time`, `best_kills`, `wins`, `fastest_win`) to existing gameplay code.

**Implemented Grimoire**
- The title menu opens a `grimoire` state with SKILLS and SUPERS tabs.
- Ordinary skills come from Role 2's `SKILLS`; the super comes from `SUPERS`.
- Skill states use existing V2 data: unlocked list, `skills_seen`,
  `skills_maxed`, and missing data falls back safely to locked.
- Super states use `supers_discovered` and `unlocked.supers`. The current Role 2
  flow records a taken super through `discover_super`; it does not distinguish
  a discovered super from an unlocked super, so the Grimoire renders it
  UNLOCKED. Future Role 2/4 integration can populate unlock events separately.
- Keyboard supports left/right for tabs and up/down for entries. Mouse and
  touch support tab, entry, back, and title navigation within this screen.

**Implemented Records and Settings**
- The title menu opens `records` and `settings`; Escape/back, the on-screen
  back target, mouse, and touch return to the title.
- Records are read-only and use existing V2 save data: total runs, aggregate
  victories, derived defeats, Standard best time/kills/fastest win, Infinity
  best score/round, and current held gold. Run completion remains recorded by
  the existing world finish path; the screen does not record runs. Lifetime
  enemy-kill and boss totals are not currently available.
- Settings use V2 `settings` fields `music_volume`, `sfx_volume`,
  `screen_shake`, and `flash`. Keyboard arrows/Enter, mouse, and touch adjust
  options; volume is applied immediately. Reset restores defaults while
  retaining unknown setting keys and other save progress. Failed writes are
  indicated on screen.
- Automated coverage is in `tests/test_role1_records_settings.py`. Full
  automated tests and compile checks passed; no manual gameplay verification
  has been performed.

### 3.2 UI toolkit (`ui.py`)
A tiny immediate-style toolkit used by ALL menus:
- `Button(rect, label, on_press, enabled=True)`, `Label`, `ProgressPips`, `ListView(rows, row_h, scroll)`, `Panel`, `Toggle`, `Slider`.
- Input unified: keyboard focus (up/down/left/right/enter/back), mouse click, touch tap and drag-scroll. A focus ring is drawn for keyboard users.
- Minimum tap target 24x24 logical px. Back button always top-left (or Esc/Back).
- Everything draws with the existing font and palette. Render text through the cache; do not create surfaces per frame.
- Screen stack: `ScreenManager.push(screen) / pop() / replace(screen)`; each `Screen` has `enter()`, `exit()`, `handle(event)`, `update(dt)`, `draw(surf)`. Map the existing states onto screens without changing behaviour of `play`.

### 3.3 Screens
1. **Title**: START RUN, MODES (only shows modes the save has unlocked; `infinity` appears locked with its unlock hint until earned), UPGRADES, SKILL BOOK, STATS, SETTINGS, QUIT. Quit hidden on mobile.
2. **Upgrade shop**: existing 6 upgrades, restyled for touch, with level pips, cost, owned/maxed state, and a confirm-on-tap flow. Keep `META` data in `data/meta.py`. New permanent upgrades may unlock **skills** (see 3.4).
3. **Skill book (collection)**: two tabs, SKILLS and SUPERS.
   - Each entry shows icon colour + name + state: `LOCKED` (name hidden as `???`, shows the unlock hint), `UNLOCKED`, `SEEN` (appeared in a run), `MAXED` (reached max level once).
   - Detail panel: description per level (from the skill definition), tags, and for supers the requirement list with **owned/needed** progress (e.g. `MULTI BOLT 3/3`, `RAPID FIRE 1/3`). Undiscovered supers show `??? + ???` with hint text if defined.
   - Data comes from `SKILLS` / `SUPERS` (Role 2). If a definition is malformed, skip it and log; never crash.
4. **Stats/records**: per mode best time/kills/score, wins, runs, total gold, bosses defeated, enemies seen.
5. **Settings**: music volume, SFX volume, mute, screen shake on/off, flash on/off (accessibility), (later) control layout for touch. Apply immediately; persist in `settings`.
6. **Mode select**: lists modes from `data/modes.py` (Role 3). Locked modes show their unlock condition. Standard is always available.
7. **Result screens** (game over / victory): add buttons (RETRY, MENU, and on victory `CONTINUE INFINITY` if Role 3 enables it and the save allows it).

### 3.4 Unlock system
Unlock rule strings (used by skills, supers, modes, characters): `default`, `gold:<n>` (purchased in a shop page), `wins:<n>`, `mode_win:<mode>`, `kills:<n>`, `boss:<id>`, `super_only` (only obtainable via a super).
- `save.is_unlocked(...)` is the single source of truth. Role 2's offer pool must call it.
- Newly unlocked items trigger a small non-blocking toast on the next menu screen ("NEW: HAILSTORM!").
- A second shop tab "SKILL UNLOCKS" sells skills with `gold:<n>` rules.

## 4. Files you own
`save.py`, `ui.py`, `screens/*`, `data/meta.py`, tests for save/UI. You may touch `game.py` only for the state-machine glue (agree with the integrator) and `font.py` to add glyphs.

## 5. Acceptance criteria (examples; write one card per item)
- A v1 save from the original game loads and keeps gold and shop levels.
- Corrupt save -> default save, game starts, original file backed up as `.bak`.
- Every screen can be fully operated with: keyboard only; mouse only; touch (simulated as mouse events) only.
- Skill book hides locked skill names; unlocking one in the shop reveals it immediately and shows the toast.
- Settings persist across restarts; volume changes are audible immediately.
- No screen creates new Surfaces per frame (profile by running 600 frames and checking allocation count is stable).

## 6. Testing
- Unit tests for `migrate`, `record_run`, `is_unlocked` with fixtures (v1, v2, corrupt).
- Headless screenshot per screen (960x540 PNG) attached to the PR.
- Scripted navigation test: simulate key presses through every screen and back; assert no exception and the state returns to title.

## 7. Dependencies on other roles
- **Role 2** provides `SKILLS` and `SUPERS` (schema in the contract). Until then, create 3 fake skills in a test fixture.
- **Role 3** provides `MODES` (id, name, unlock rule, description). Until then, hard-code `standard` + a locked `infinity` placeholder.
- **Role 4** provides mobile input actions (`input.py`); use their action names when available.

## 8. Pitfalls
- Font only has uppercase, digits and limited punctuation. Check every string.
- Cap list lengths and scroll; 320x180 is tiny. Test the longest names (14 chars).
- Do not store sensitive or personal data in the save. It is a game save only.
- Do not rename IDs once released (breaks saves). Use migration if you must.
- Never write the save every frame; write on meaningful events (purchase, run end, settings change).

## 9. Card template
```
Title:
Player-facing behaviour:
Acceptance criteria:
Files/systems touched:
Owner / Reviewer:
How it will be tested:
Risks / contract changes:
```

## 10. Skills to consult (Role 1)

Read the shared note in 00_SHARED_CONTRACT.md section 12 first (how to load or find skills).

Likely relevant skills (names from the repo catalog, UNVERIFIED; confirm before use):
- `save-systems`: save formats, versioning, migration, atomic writes, corruption handling.
  Use it for: save v2 schema, `migrate()`, backup (.bak), safe writes on mobile.
- `input-systems`: unified keyboard / mouse / touch / gamepad handling, rebinding.
  Use it for: the UI toolkit's focus + tap handling (coordinate with Role 4's `input.py`).
- `pygame-core`: loop structure, surface handling, event pumping (the one skill known to be read).
  Use it for: screen stack structure, avoiding per-frame allocations in menus.

What to look for in them: how to version a save safely; how to test corrupt/old saves;
how to keep UI responsive to both touch and keyboard focus.

Rules: our contract overrides skill advice on file locations, the font limits,
and the 24x24 minimum tap target. Do not add dependencies a skill suggests unless
the integrator approves.

## 11. Starter prompt for your AI
> "I own Role 1 (meta progression and menus) of CRYPT RUSH. Read ../../../00_SHARED_CONTRACT.md, CRYPT_RUSH_CONTEXT.md and ROLE1_META_PROGRESSION_MENUS.md. Start with 3.1 (save v2 + migration + tests), then 3.2 (UI toolkit). Keep PRs small and tell me before changing any shared format."


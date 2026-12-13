# CRYPT RUSH: AI Handoff & Context File

Purpose: let any AI coding agent pick up this project mid-stream, understand every decision, and upgrade it without re-deriving anything. Read this whole file before editing `crypt_rush.py`.

---

## 0. TL;DR

- **What:** CRYPT RUSH is a complete 16-bit-style survivor roguelite (Vampire-Survivors-like) in **one Python file** (`crypt_rush.py`) using **only pygame-ce**. There are no external assets. All art, font, sound effects and music are generated in code at start-up.
- **Original request (verbatim):** "we're building a complete 16 bit game with python only, complete start to end game, addicting". The user's first message was "use this skill https://github.com/gamedev-skills/awesome-gamedev-agent-skills".
- **Status:** the full loop works: title → run → level-ups → events → boss → victory/death → gold → shop → repeat. It was tested headlessly with bots. It has **not** been playtested by a human and the audio has **not** been heard (see §12).
- **Run it:** `pip install pygame-ce` then `python crypt_rush.py`.
- **Player:** the user is Marjhun, a developer/IT student. Keep the game Python-only unless they say otherwise.

---

## 1. The skill repo

**Repo:** https://github.com/gamedev-skills/awesome-gamedev-agent-skills

What the repo page says: 79 game-dev skills plus a **router**, covering Godot, Unity, Unreal, Roblox, three.js, Phaser and 6 more engines (pygame, LÖVE, Defold, Ebitengine, PixiJS, Bevy, per the catalog). It installs into a local coding agent (e.g. `npx skills add gamedev-skills/awesome-gamedev-agent-skills`, or Claude Code plugin commands). **This is not possible inside a claude.ai chat sandbox.** In chat, the practical approach is to read individual `SKILL.md` files and follow them.

**What was actually read vs. only seen:**
- Read (via mirrors): `pygame-core`. Its guidance, as used: use **pygame-ce**; events → update → draw → flip loop; delta-time movement; pump events every frame; headless testing with dummy SDL drivers.
- Seen only as names or descriptions in the catalog (full text **not** read): `game-feel`, `audio-design`, `save-systems`, `roguelike`, `game-ai`, `input-systems`, `prototype-fast`, `game-jam`. The game-feel techniques used (trauma-based screen shake, hit-stop, flash-on-hit) came from general knowledge, not from reading those files.

**Fetch gotcha:** `web_fetch` on `github.com/.../blob/main/skills/other-engines/pygame-core/SKILL.md` was rejected ("URL not in prior results"). The workaround was `web_search` for the skill name, which returned these mirrors:
- https://skills.sh/gamedev-skills/awesome-gamedev-agent-skills/pygame-core
- https://claudeskills.info/skills/gamedev-skills/awesome-gamedev-agent-skills/pygame-core/
- https://claudemarketplaces.com/skills/gamedev-skills/awesome-gamedev-agent-skills/pygame-core

**If you can, read these for upgrades:** `game-feel`, `audio-design`, `game-ai`, `roguelike`, `save-systems`, `input-systems` (gamepad), and any pixel-art/asset skill. Search for them by name the same way.

---

## 2. Design decisions (and why)

| Decision | Reason |
|---|---|
| Genre: survivor roguelite | Auto-fire means simple controls. Level-up picks create "one more run" pull. Meta-progression (gold → permanent upgrades) rewards every run. It is the most proven "addicting" loop achievable with procedural assets only. |
| Internal res 320×180, scaled up | Authentic 16-bit look. Cheap to render. Integer-ish scaling via `pygame.SCALED`. |
| 100% procedural assets | The user said "python only". Sprites are text-art rows, the font is a hand-made 3×5 bitmap, tiles are generated, audio is synthesised. Nothing to ship or lose. |
| One file | Easy to share and hand off. Split into modules only if it passes ~2–3k lines. |
| `Game.step(dt)` as single-frame entry | Enables headless bot testing and screenshots without a real loop. |
| `Game.get_move()` as the only movement input | A bot can replace it by assignment (`g.get_move = bot`). |
| Standard progression runs about 20 minutes | Staged bosses and recurring waves sustain a longer survivor run with a clear finale. |

---

## 3. Architecture of `crypt_rush.py`

File order: docstring → imports → constants/colours → helpers → font → save → sprite data → `Art` → `Audio` → data tables → entity classes → `Game` → `main()`.

### Constants
`W,H=320,180`, `SCALE=4`, `FPS=60`, Standard finale boss milestone at 19:00 (nominal run target about 20 minutes), `MAX_ENEMIES=150`, `SAVE_PATH` (next to the script: `crypt_rush_save.json`).

### Helpers
`clamp`, `need_xp(level)`, `midi_freq`, `fmt_time`, `text_surf` / `draw_text(dst,s,x,y,color,scale,align,shadow)` (`align` is `"l"`, `"c"` or `"r"`), `draw_bar`.

### Classes
- `Art`: pre-renders everything. `frames[kind]` and `flash[kind]` are lists of `(right_facing, flipped)` surface pairs. Also `tiles`, `variant`, `tomb`, `shadows`, `vignette`, `dim`, `white`, `icon`.
- `Audio`: `play(name)`, `music(name)`, `toggle_mute()`. Safe if the mixer is unavailable (`self.ok=False`, everything no-ops).
- `Player`: all stats are plain attributes (see §5). `upg` is a dict of upgrade key → level.
- `Enemy`, `Bolt` (uses `__slots__`), `Gem` (`__slots__`).
- `Game`: owns everything else.

### Game states (`self.state`)
`splash`, `title`, `modes`, `shop`, `grimoire`, `records`, `settings`, `play`,
`levelup`, `pause`, `gameover`, `victory`. `set_state()` resets `state_t`.
Result screens ignore input for 0.8 s. The title menu opens the shop, Grimoire,
Records, and Settings; these meta screens return to the title.

### `Game.update_play(real_dt)` order
1. decay trauma, flash timer, end-timer (calls `finish()` when it expires)
2. if `freeze>0`: consume it and **return** (hit-stop)
3. `dt = real_dt * timescale` (slow-mo on death or win)
4. player move, iframes, regen, auto-fire, `update_blades`, `update_nova` (skipped when `dying`)
5. `update_bolts`, `update_enemies` (includes `boss_ai`), `update_bullets`, `director` (spawns and events), `update_gems`
6. particles, floating texts, cull dead enemies
7. if `pending>0` level-ups: `begin_levelup()` switches state to `levelup`

### Draw
`draw()` dispatches by state. `draw_world` (floor tiles → gems → y-sorted enemies/player → blades → nova ring → bolts and bullets → particles → damage text → vignette → white flash) then `draw_hud`, then overlays (`draw_levelup`, `draw_pause`, `draw_result`). Screen shake offsets the camera by `trauma² × 7` px when enabled in persisted Settings; the flash overlay is also accessibility-toggleable.

### Display
`set_mode((320,180), SCALED|RESIZABLE, vsync=1)`. On `pygame.error` it falls back to a 1280×720 window with manual `transform.scale` (`self.manual=True`). Both paths were tested.

---

## 4. Art & asset pipeline

### Palette (`PAL` char → colour)
`k` black, `w` white, `r` red, `o` orange, `y` yellow, `g` green, `G` dark green, `c` cyan, `b` blue, `p` purple, `P` dark purple, `n` pink, `a` gray, `A` dark gray, `B` brown, `s` skin, `e` black (eyes). `.` is transparent.

### Sprites
Defined as lists of equal-width strings (`PLAYER_A/B` 11×14, `BAT_A/B` 11×6, `SKEL_A/B` 11×13, `OOZE` 13×10, `BOSS` 16×18 drawn at **2× scale**, `TOMB` 8×9). `make_sprite(rows, scale)` builds the surface. Animation frames: player A/B differ only in the feet row. The ooze's second frame is a squashed scale of the first. The boss uses one frame, with a bob offset in code.

**To add a sprite:** write rows, add it to the `sets` dict in `Art.__init__`, and the flash and flip variants are generated automatically (`silhouette()` uses `pygame.mask`). Verify row widths are consistent. Short rows are padded transparent, which can skew a sprite.

### Hit-flash
`silhouette(surface)` → white version via `pygame.mask.from_surface(...).to_surface(setcolor=white, unsetcolor=transparent)`. It is drawn for 0.08 s after a hit.

### Floor
Six 16×16 tiles (plain ×2, crack, moss, bones…) generated with a seeded RNG. A tile is chosen per world tile via a coordinate hash and the `variant` table. Tombstones appear where `hash % 61 == 0`. The world is infinite. Only visible tiles are blitted.

### Vignette
Concentric alpha ellipses drawn from large to small onto an SRCALPHA surface. **Draw order matters** (largest and most opaque first).

### Font
Custom **3×5 bitmap font** in `_RAW_FONT` (A–Z, 0–9, `. : ! ? + - / % ' , < > ( ) = * #` and space). Glyph rows are separated by `/`. `text_surf` caches rendered strings (cache cleared above 900 entries). Scale 1 = 4 px advance. The `"X_"` key is a leftover (a small × glyph) and is unused. **Lowercase is uppercased automatically.**

### Screenshots
Run the game headless with `SDL_VIDEODRIVER=dummy` and save `pygame.transform.scale(g.canvas,(960,540))` to PNG, then view it. This is how the art was checked. See §9.

---

## 5. Gameplay numbers (current, after tuning)

### Player (`Player.__init__`)
- HP = 100 + 12×VIGOR. Speed = 68×(1+0.04×HASTE). `dmg_mult` = 1+0.06×MIGHT. `xp_mult` = 1+0.10×GREED.
- `bolt_dmg=12`, `interval=0.66 s`, `count=1`, `pierce=0`, `crit=0.08` (×2 damage), `magnet=34 px`, `regen=0`.
- i-frames 0.6 s after a hit. Targeting range 165 px. Bolt speed 235, life 0.9 s, 0.17 rad spread between multi-bolts.
- The boss counts as 5× closer when auto-targeting (`d *= 0.2`).

### XP
`need_xp(L) = int(5 + 4.2L + 0.07L²)`. Gems: bat 1, skeleton 2, ooze 5, boss 80. Gem cap is 260 (the oldest is converted to XP). 1.2% of kills drop a heal gem (+20 HP).

### Enemies (base HP scales by `(1 + t/600)` in Standard, before stage multipliers)
| kind | hp | speed | contact dmg | xp | radius |
|---|---|---|---|---|---|
| bat | 6 | 70 | 8 | 1 | 5 |
| skel | 20 | 44 | 12 | 2 | 6 |
| ooze | 55 | 29 | 18 | 5 | 7 |
| boss (Lich) | 15000 | 28 | 22 | 80 | 14 |

Bats weave sinusoidally; the others wobble slightly to avoid perfect stacking. Enemies more than 330 px away are teleported back to a spawn ring (200 px). Cap is 150 enemies (boss summons may exceed it by up to 20).

### Director (`Game.director`)
Standard spawn rate follows the 20-minute curve in `data/modes.py` (0.65/s base, gradually rising to about 4.3/s at 20 minutes, 1.25x pressure after 15:00, ×0.55 while a boss lives); non-boss HP grows as `1 + t/600` before stage multipliers. Kind weights: bat `max(0.25, 1−t/150)`, skel `min(1,t/40)×0.7`, ooze 0 until t=70, then up to 0.5.
Standard scripted events include the 40 s bat line, 95 s skeleton ring, recurring twists and enemy waves about every 45–90 seconds through the late game, denser Ashen Depths cinder/ember surges after 15:00, and six staged bosses at 3:00, 6:00, 9:00, 12:00, 15:00, and 19:00. Standard boss HP uses 24% of base HP times each boss's rising signature factor. Their attacks have individual telegraphs; spinning spiral barrages leave avoidable gaps. The final Rift Stalker ends the run directly without a skill reward. Infinity schedules a boss every five minutes, and boss HP increases by 15% of base per Infinity round so recurring bosses keep scaling.

### Boss AI (`boss_ai`)
Each boss has its own pattern pool: Lich fire spiral/aimed volleys, Warden bone barrages, Matriarch silk fan/cross, Colossus cinder spiral/barrage, Mire Matron spray/bloom, and Rift Stalker cross/spiral. Warnings are 0.65–0.75 s; spiral barrages curve during flight and maintain gaps for dodging. Boss bullet caps remain 120; boss knockback is ×0.12.

### Upgrades (`UPGRADES`; each has key, name, desc, max, col, fn)
dmg ×1.25 (max 8) · rate ×0.83 interval (8) · multi +1 bolt (4) · pierce +1 (4) · speed ×1.10 (5) · magnet ×1.12 (5) · vigor +25 max HP & heal (6) · blades +1 orbiting blade (5) · nova shockwave level (5) · regen +0.7 HP/s (4) · crit +10% (5).
Blades: radius 27, 0.3 s per-enemy cooldown, damage (7+1.5n)×dmg_mult. Nova: interval `max(2.2, 6.2−0.85·lvl)`, radius 48+14·lvl, damage (14+7·lvl)×dmg_mult. When the pool is exhausted, a "Second Wind" heal card appears.

### Meta shop (`META`; key, name, desc, max, cost(level))
vigor (40+30L, max 10) · might (50+40L, 10) · haste (40+40L, 5) · greed (60+40L, 8) · reroll "LUCK" (100+100L, 3) · revive "SECOND LIFE" (250, 1).
Gold per run: `kills//4 + int(time/6) + (100 if won)`.

### Save file
Role 1 owns V2 in `game/rooms/role1_onnillou_meta/save.py`. The active format has
`version`, `gold`, `runs`, `meta`, `unlocked`, `collection`, `records`, and
`settings`. Legacy saves with no `version` or `version: 1` are migrated to V2
and backed up before the atomic replacement. Desktop uses an OS user-data
directory for new saves, while an existing script-folder save remains in place
for migration compatibility. Mobile uses an app-private writable directory.
Loading tolerates missing/corrupt/wrong-typed values; unsupported future
versions are loaded without known-progress loss and are never overwritten.
Writing uses `.tmp` plus `os.replace`. Existing gameplay code may still read
`best_time`, `best_kills`, `wins`, `fastest_win`, and `meta` through the
compatibility aliases on `SaveData`.

### Room 1 Records and Settings
Records display the existing completed-run count, aggregate victories and
derived defeats, Standard best time/kills/fastest win, Infinity best score and
round, and current held gold. Run completion remains owned by the existing
world finish path; the Records screen is read-only. Cumulative enemy kills and
boss totals are not currently persisted and are intentionally not displayed.
Settings use the V2 fields `music_volume`, `sfx_volume`, `screen_shake`, and
`flash`. Volume changes apply immediately through `Audio`; changes and reset
defaults are saved with the existing V2 API. Keyboard, mouse, and touch
navigation are supported. These screens have automated coverage but have not
been manually playtested.

### Room 1 Grimoire
The title menu includes a GRIMOIRE entry. It opens a `grimoire` state with
SKILLS and SUPERS tabs. The screen reads Role 2's `SKILLS` and `SUPERS`
definitions directly and renders only their names, descriptions, category,
tags, unlock rule, and super requirements. Locked entries show `???`.
Skill states are `LOCKED`, `DISCOVERED`, `UNLOCKED`, or `MAXED`, based on
`unlocked.skills`, `collection.skills_seen`, and `collection.skills_maxed`.
There is no separate discovered/unlocked super distinction in the current
Role 2 save flow: `supers_discovered` or `unlocked.supers` is rendered
`UNLOCKED`, while all other supers are `LOCKED`.

---

## 6. Audio design

- Mixer: `pre_init(22050, -16, 1, 512)`. After init, the actual rate and channels are read back. If channels==2, mono buffers are duplicated into stereo. Channel 0 is reserved for music.
- `Audio.tone(freq, dur, wave, vol, slide, duty, noise, vib)` renders a float list (waves: square, tri, saw, noise). SFX are tiny sequences (`seq(...)`) built once at start.
- SFX names: shoot, hit, kill, gem, hurt, levelup, nova, boss, select, confirm, buy, deny, win, lose. `play()` rate-limits shoot/hit/kill/gem to one per 45 ms and picks a random variant.
- Music: `_render_track(name)` renders 4 chords × 16 sixteenth-steps in pure Python (bass triangle + pulse arpeggio + kick/snare/hat). `calm` = 128 BPM, Am–F–C–G, ≈7.5 s loop. `boss` = 156 BPM, Am–Am–F–E, ≈6.2 s loop. Both are pre-generated at start (≈0.2 s observed), then looped on channel 0; the V2 Settings screen controls channel volume (default 0.34).
- Music switches to `boss` on the Lich event and back to `calm` on the result screen.
- **Never heard by a human.** Tune volumes and timbres by ear.

---

## 7. Controls & UX

WASD/arrows move. Enter/Space confirm. 1/2/3 or A/D + Enter pick a card. R rerolls. P/Esc pauses (in pause: Enter resumes, G or Q gives up and keeps gold). M mutes. F11 fullscreen. Losing window focus during play auto-pauses. There is **no gamepad or mouse support yet**.

---

## 8. Balance history (so you don't repeat dead ends)

1. First version: a "flee-only" bot never levelled, and enemies capped at 150. Not representative.
2. A smarter bot (16-direction sampling, gem seeking, bullet avoidance) won easily with a low boss HP of 2,400 (boss dead in ~6 s) and lowest HP 73–100.
3. Gentler opening (XP curve, hp scaling) after seeds that died at ~1:20 with level 2–3. **Root cause was a bot bug, not game balance** (see §10).
4. Final tuning: faster and meatier enemies (table above), player speed 72→68, spawn ramp ×1.25, boss HP 15000.
5. Final bot sweeps: "sensible pick" bot wins at 4:25 and 4:43 (lowest HP 16 and 52); random-pick bot wins at 5:31 and 5:48 (lowest HP 29 and 60). Only 2 or 3 seeds per config finished in the time limit, so **statistics are thin**.

Interpretation: the bot is a competent dodger, so humans will likely die more. The aim was tension (HP dipping low) with the boss fight lasting longer than ~20 s. Tune using real play.

---

## 9. Testing harness (not shipped as files; recreate as needed)

All tests run headless:
```python
import os
os.environ["SDL_VIDEODRIVER"]="dummy"; os.environ["SDL_AUDIODRIVER"]="dummy"
import pygame, crypt_rush as cr
cr.SAVE_PATH = "/tmp/test_save.json"      # never touch the real save
g = cr.Game()
g.get_move = my_bot                        # returns (dx, dy) or normalised vector
g.new_run(start=True)
while g.state in ("play","levelup","pause"):
    if g.state == "pause": g.set_state("play")        # dummy driver fires WINDOWFOCUSLOST
    if g.state == "levelup": g.sel = 0; g.pick_upgrade(); continue
    g.step(1/60.0)
print(g.result)   # dict: won, gold, time, kills, level, new_time, new_kills
```
Screenshot: `pygame.image.save(pygame.transform.scale(g.canvas,(960,540)), "/tmp/x.png")`.

**Bot used for balance** (16 directions; re-plans ~8×/s; scores each by gem attraction, minus enemy and bullet proximity within a 28 px look-ahead, plus a small momentum bias). **Reset its internal timer when `g.time` goes backwards (new run).** Failing to do that was the big bug.

**Pick strategies:** random (`random.randrange(len(g.choices))`) and "sensible" (priority: multi, dmg, rate, blades, nova, pierce, vigor, crit, speed, magnet, regen).

**Already verified:** idle death → revive → game over; result-screen input gating; give-up from pause; shop purchases and denial when poor; save round-trip; corrupted and wrong-typed save files; no-audio path; manual display fallback; heavy-scene timing (≈5 ms/frame with 150 enemies on dummy video).

---

## 10. Pitfalls & lessons (read before you debug)

1. **Dummy SDL driver emits `WINDOWFOCUSLOST`**, which auto-pauses the game. In tests force `set_state("play")`.
2. **Bot time-state bug:** if a bot caches "last decision at g.time=T" and a new run resets `g.time` to 0, it freezes for T seconds. Always reset on `g.time < last_t`.
3. **Never `pkill -f sweep.py`** from a shell whose command line contains "sweep.py". It kills your own shell and the rest of the command silently never runs.
4. **Tool time limit:** 300 s per bash call. Full survival runs take 50–90 s wall each. Run sweeps in the background (`nohup timeout 280 python3 sweep.py ... > /tmp/out.txt 2>&1 &`), then `sleep` and read the files. Parallel runs slow each other down.
5. **Vignette order** (large → small, opaque → transparent) or the centre goes dark.
6. **`pygame.SCALED` needs a real or dummy video driver** with a renderer. A "no fast renderer" warning is harmless.
7. **Sprite row widths** must match. Pad with `.`.
8. **Surface.fill on SRCALPHA** with a 3-tuple sets alpha 255, which is what the font renderer relies on.
9. **Memory/CPU:** particles capped at 500, floating texts at 40, gems at 260. Keep these caps when adding effects.
10. Per-frame allocations: avoid creating Surfaces per frame (use caches such as `_text_cache`, the pre-flipped frames, and the `Art` surfaces).

---

## 11. Upgrade roadmap (prioritised)

**High value, low risk**
- Gamepad support: map axes to `get_move()`, button 0 to confirm, start to pause. Handle `JOYDEVICEADDED`.
- A proper "how to play" screen and an on-screen hint for R (reroll) when rerolls > 0.
- Per-run stats screen (damage by source, upgrades taken). Track in `hurt_enemy`.
- Difficulty modes or "curse" level (more enemies, more gold). Hook in `director` rate and `finish` gold.

**Content**
- More enemy types (shooter, charger, splitter, elite with a crown). Add to `ETYPES`, `Art` sets, `pick_kind`, `draw_enemy`.
- Second boss or a mid-boss at ~2:00. `boss_ai` is hard-wired to one boss. Generalise it by kind.
- New weapons as upgrades (boomerang, fire trail, homing missiles) and **weapon evolutions** when two upgrades max out.
- Treasure chests from elites granting free upgrades; vacuum-all-gems pickup.
- Multiple characters unlocked with gold (different base stats and starting weapon). Extend `Player`.
- Achievements, daily seed (`random.seed(date)`), endless mode after victory.

**Polish**
- Animated tiles/torches; screen-edge enemy arrows for the boss; weapon-hit sound variants; combo or kill-streak feedback; a title-screen bat parallax; further accessibility options beyond the existing screen shake and flash toggles.
- Replace pure-Python music rendering with a lookup if start-up becomes slow (currently ≈0.2 s).

**Engineering**
- Split into modules when it exceeds ~2–3k lines (`art.py`, `audio.py`, `entities.py`, `game.py`).
- Add automated tests from §9 into a `tests/` folder. Add a CI-style headless smoke test.
- Package with PyInstaller. Note `SAVE_PATH` is script-relative. For a frozen app, move it to a user data dir.

---

## 12. Known gaps / unverified

- **Audio never auditioned**: levels, harshness, loop clicks at track boundaries are unknown.
- **Never run on a real display**: `SCALED`, vsync, the fullscreen toggle, HiDPI behaviour.
- **No human playtest**: difficulty is calibrated to a bot only. Early-game feel and boss duration need real feedback.
- **Result and shop screens** were generated but not visually reviewed. **Title, mid-game, boss and level-up screens were reviewed** and looked correct.
- No gamepad, no mouse, no remapping, no localisation (font is A–Z only).
- Statistics from sweeps are small samples (2–3 finished seeds per configuration).

---

## 13. How another AI should continue (workflow)

1. Read this file, then skim `crypt_rush.py` (start with the `Game` class).
2. `pip install pygame-ce`. Run the headless smoke test (§9) to confirm a clean baseline.
3. Make **small, single-purpose edits**. After each, run the smoke test and a screenshot.
4. Keep the constraints: Python only, no external assets, single-file unless splitting deliberately, graceful degradation (no audio, no SCALED).
5. When changing balance, record before/after sweep results in §8 and keep runs ≤280 s per bash call.
6. Ask the user for playtest feedback before large balance changes.
7. If you need the skill repo content, search for the skill name and use the mirrors in §1. Don't assume the GitHub blob URL will fetch.

**Suggested prompt to resume:**
> "Continue CRYPT RUSH. Context file attached. First run the headless smoke test, then implement [feature]. Keep it Python-only with pygame-ce, update the context file's sections 5, 8 and 11 when done."

---

## 14. File inventory

- `crypt_rush.py`: the game (delivered).
- `CRYPT_RUSH_CONTEXT.md`: this file (delivered).
- `crypt_rush_save.json`: created at runtime next to the script. Delete it to reset progress.
- Helper scripts used during development (`bot.py`, `sweep.py`, `shots.py`, `edge.py`, `edge2.py`, `trace.py`) lived only in the build sandbox and were **not delivered**. Recreate from §9 if needed.

## 15. Recent gameplay additions (2026-12-13)

- Title screen subtitle is now the in-world line **THE DEAD DO NOT REST**.
- Field XP crystals seed more densely and replenish around the player while exploring; newly replenished crystals remain outside the visible camera area and appear as the player travels.
- Boss encounters suppress ordinary enemy waves. After each non-final boss is defeated, the run pauses for a SOUL SIGIL reward: choose one currently owned, upgradeable skill to improve. Nearby gems magnetize after the choice, then play resumes. The final Standard boss proceeds directly to victory with no unusable post-finale skill reward.
- Watcher Eye base shots are fast, spiky projectiles. Purple evolution performs rapid sword-like cuts from the eye. HAILSTORM consumes MULTI BOLT and RAPID FIRE and releases a visible, damaging 16-bolt ring every fourth base shot.
- WATCHER EYES grants eight base eyes through level 8; level 9 is a separate awakening choice among the three evolutions. Purple Eye now emits repeated multi-target cut marks. Every XP level-up includes one free keyboard/tap reroll, in addition to purchased meta rerolls.
- Standard boss durability now starts at 40% of the 15,000 base and uses ascending signature multipliers through the 3.0x Rift Stalker; phase-two attack intervals are shorter, spirals denser, and the Colossus/Stalker use warned oversized orbs. Standard spawn pressure rises after 7:00 toward a 6.3/s cap, while scripted late waves remain. Mobile low-effects mode bounds live regular enemies at 110 (desktop remains 150).
- Android main-menu touch is treated as tap-on-release with a movement threshold, preventing a swipe across menu rows from activating an item. Studio intro cover-crops the supplied image to fill ultra-wide landscape edges; title fade reuses a cached overlay instead of allocating a surface per frame. These input, visual, and performance changes have headless/unit coverage but remain unverified on a physical phone.
- Mouse selection and clicks cover the new reward cards and page controls as well as existing title/result actions; keyboard navigation remains available.
- Automated coverage is in `tests/test_expansion_field_and_eye.py`, `tests/test_role1_records_settings.py`, and `tests/test_role3_modes.py`. Device/phone verification remains outstanding.

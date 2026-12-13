---
name: crypt-rush-role3-enemies-bosses-modes
description: Instructions for the developer (and their AI) who owns CRYPT RUSH enemy types, boss fights, round twists, difficulty pacing, the spawn director and Infinity mode. Use when working on enemies, bosses, waves/events, difficulty scaling, or game modes.
---

# ROLE 3: Enemies, Bosses & Modes

**AI startup:** Read this room's `SYSTEM_PROMPT.md` first, then follow its required project-context and update-log instructions.

Read `../../../00_SHARED_CONTRACT.md` and `../../../CRYPT_RUSH_CONTEXT.md` first.

## 1. Your mission
Control **what the player fights and how the run is paced**:
- Enemy types and their behaviours
- Boss fights
- **Round twists** (temporary rule changes that make a stretch of the run feel different)
- Difficulty pacing (spawn curves, HP scaling, events)
- **Game modes**: the **Standard** run and **Infinity** mode

**Standard worlds:** Standard targets an approximately 20-minute run. THE CRYPT opens with the Lich at 3:00, followed by the Bone Warden at 6:00 and Crypt Matriarch at 9:00. Defeating the Matriarch moves the run into WORLD 2: ASHEN DEPTHS, replacing the regular monster pool with Wraiths, Crypt Hounds, Ember Adepts, Mire Wisps, and Cinder Husks. The Ash Colossus at 12:00, Mire Matron at 15:00, and Rift Stalker at 19:00 follow in sequence; the Rift Stalker is the Standard finale. The schedule keeps scripted enemy waves active throughout both worlds, including the final minutes. Infinity remains additional endless content, with a boss every five minutes and rising boss HP as the run advances.

You do not own skills (Role 2) or menus/saves (Role 1). You register your enemies/modes in data tables; they display and persist them.

## 2. Current implementation
- `data/enemies.py`: `bat, skel, ooze, bone_splinter, bone_fragment, shooter, wraith, crypt_hound, ember_adept, mire_wisp, cinder_husk, boss` definitions with stats, AI parameters, tags, and world-specific spawn rules. The Shooter (14 HP, speed 34, contact damage 8, 3 XP) keeps distance and fires 8-damage shots after a 0.55 s telegraph. It begins spawning at 60 s, has weight 0.3 and a 12-enemy cap. The Bone Splitter starts spawning at 100 s with a cap of 8; on death it releases up to two low-HP Bone Fragments, respecting the 150-enemy cap. The Mire Wisp keeps its distance and telegraphs a radius-54 healing pulse for 0.65 s; it restores up to 10 HP to the three most injured nearby regular enemies and never heals bosses. It starts in Ashen Depths with a cap of 4. The Cinder Husk pauses to telegraph a radius-48 blast for 0.9 s; it deals 14 damage if the player remains inside, then dies. It starts spawning in Ashen Depths with a cap of 8.
- `data/modes.py`: Standard schedules six bosses at 3:00, 6:00, 9:00, 12:00, 15:00, and 19:00, plus scripted enemy waves and twists through the finale. Standard boss HP is 40% of the 15,000 base, multiplied by an ascending signature factor from Lich (1.0) through Rift Stalker (3.0). A defeated boss has a seven-second breather; if its next milestone has not arrived, the next boss waits until the scheduled time. The Matriarch-to-Ashen transition remains defeat-gated. FAST ROUND raises enemy speed by 30% for 40 s; ARMORED ROUND gives newly spawned regular enemies 60% more HP for 40 s. Infinity rotates FAST ROUND, SWARM, and ARMORED ROUND on twist rounds and bosses every five minutes; boss HP grows by 15% of base per Infinity round without a fixed cap, so returns remain harder.
- Standard spawn pressure ramps from the seven-minute point toward a 6.3/s cap near the finale; scripted waves remain active after 15:00. Regular spawns pause while a boss is alive, then resume after its reward/transition. Standard non-boss HP grows as `1 + t/600` before boss-phase multipliers; desktop cap remains 150 (mobile low-effects cap is 110).
- `data/bosses.py`: six boss definitions across THE CRYPT and ASHEN DEPTHS. Phase 2 starts below 50% HP; each boss has distinct warned attacks and summon pacing. Boss bullets are capped at 120 alive; defeating the Rift Stalker triggers `win_sequence()` directly without a post-finale skill reward.
- `data/modes.py` also defines Infinity. Room 3 provides `start_mode("infinity")`, `continue_infinity()`, 60-second rounds, rotating FAST ROUND/SWARM/ARMORED ROUND twists every third round, and rotating rounds through all six bosses with free level-up cards every fifth round. SWARM doubles spawn pressure and halves regular enemy HP for 40 seconds; ARMORED ROUND gives newly spawned regular enemies 60% more HP for 40 seconds. The Infinity spawn cap still applies. If that cap is full at a boss round, the director removes the farthest regular enemy to make room and grants the boss-round card only after the boss spawns. Spawn/speed/HP scaling is capped, and results include round, score, and bosses killed. Each boss has a distinct pre-rendered sprite, a name shown below the boss health bar, and a unique signature attack: the Lich uses magic rings/aimed shots, the Bone Warden fires a telegraphed radial bone barrage, and the Crypt Matriarch fires a telegraphed silk fan. Their phase-two charge and summon pacing differ. Menu entries, result display, and persistent records still need Role 1/4 integration.
- Standard now has two sequential worlds. THE CRYPT runs the Lich, Bone Warden, and Crypt Matriarch; the Matriarch defeat clears the remaining first-world enemies, announces ASHEN DEPTHS, and swaps the spawn pool. The second world introduces Wraiths, telegraphed charging Crypt Hounds, ranged Ember Adepts that fire three-shot spreads, support Mire Wisps that heal nearby regular enemies, and Cinder Husks that charge and explode, followed by the Ash Colossus, Mire Matron, and Rift Stalker. Boss attack intervals shorten in phase two, spiral barrages are denser, the Colossus/Stalker add warned oversized orbs, and summon counts increase as bosses get stronger. All attacks retain warning telegraphs and dodge lanes; boss bullets remain capped at 120. Bosses have a seven-second breather; enemy weights, HP, and speed rise across the sequence. The Rift Stalker ends Standard directly without a post-finale skill reward.
- All six bosses and the four Ashen Depths monsters have separate pre-rendered procedural sprites. Room 3 assigns sprite keys; the renderer selects the matching frame.
- The existing integration code does not yet provide `Game.emit`; room 3 hook calls are conditional and dormant until that API is added.
- Run end: `finish(won)` computes gold = `kills//4 + int(time/6) + (100 if won)`.
- Win flow: final boss dies -> no post-boss skill reward -> slow-mo, all other enemies die, `finish(True)` -> victory screen.

## 3. Deliverables (in build order)

### 3.1 Data-driven enemies (FIRST)
Move enemy stats and behaviour selection into `data/enemies.py` using the format in section 4. Port `bat, skel, ooze` with identical numbers (verify with a sweep). Behaviours live in `systems/director.py` / small behaviour functions keyed by `ai`.

### 3.2 Generalise the director and boss
- Replace the fixed timeline with **event lists** from `data/modes.py` (section 4.3). The standard mode's list must reproduce today's events exactly.
- Generalise `boss_ai` into data-driven bosses (`data/bosses.py`): ordered **phases**, each with attack patterns, speed multipliers, summon rules and a visual tint. The Lich becomes `BOSSES["lich"]` with identical behaviour.
- Emit hooks: `on_enemy_spawn`, `on_boss_phase`, `on_kill` (contract 5.4). Do not call skill code directly.

### 3.3 Vertical-slice content (build together, then expand)
- **One new enemy** with a twist (e.g. a **Shooter** that keeps distance and fires slow bullets; or a **Charger** that telegraphs then dashes). Needs a sprite (text rows, see context file section 4), flash silhouette (automatic), shadow size, and a first-seen banner.
- **One round twist** (section 5), e.g. `FAST ROUND` (+30 % enemy speed for 40 s).
- **One boss change**: e.g. add a telegraphed charge attack to the Lich at phase 2 or a new phase-3 pattern. Keep the fight within the duration target (section 6).

### 3.4 Content expansion (batches of 2 to 4)
Enemy ideas: shooter, charger, splitter (splits on death), exploder (area burst after a delay), shielded (front shield; needs flanking), healer (heals nearby enemies), teleporter, elite versions (crown, +HP, +xp, drops a chest or a skill reroll), swarm minions (very weak, many).
Boss ideas: mid-boss at ~2:00 (smaller reward), alternate final bosses selectable per run seed (the standard finale must remain one defined boss per standard run; if rotating, the integrator must approve).
Every new enemy: tags (`flying`, `armored`, `ranged`, `swarm`) so Role 2 skills can interact.

### 3.5 Infinity mode
Goal: a score-attack mode that keeps escalating until the player dies.
- **Entry** (see open decisions): after the Standard win, the victory screen offers `CONTINUE INFINITY` (the same run continues: the Crypt Matriarch is defeated, the clock keeps going and rounds begin) AND the mode is available from the menu as a fresh Infinity run.
- **Rounds:** every 60 s is a **round**. Each round announces itself with a banner (`ROUND 7`), raises difficulty, and every 3rd round applies a **twist**. Every 5th round spawns a **boss** (rotate from `BOSSES`, scaled by round number).
- **Scaling must be bounded** to stay playable and performant: use soft curves (for example HP multiplier `1 + 0.25*round` with a diminishing term after round 15; speed multiplier capped at +40 %; spawn rate capped by the enemy cap). Keep `MAX_ENEMIES` at 150 and mobile frame budget in mind; scale **quality** (HP, speed, elites, new types) rather than just quantity.
- **Rewards:** in Infinity, give XP and level-ups as normal; offer a free skill card at the start of each boss round. Gold = `kills//5 + round*10`.
- **Score:** `score = int(time) + kills + 250*bosses_killed + 50*round`. Save `best_score`, `best_round`, `best_time`, `best_kills` through `save.record_run("infinity", result)` (Role 1).
- **Fail state:** death ends the run; the result screen shows round reached and score.
- **Leaderboard-ready:** results are a plain dict so an online board can be added later (do not add networking now).

## 4. Data formats (agree with the integrator before changing)

### 4.1 Enemy
```python
ENEMIES["shooter"] = {
  "id": "shooter", "name": "SPITTER", "sprite": "shooter",
  "hp": 14, "speed": 34, "contact_dmg": 8, "xp": 3, "radius": 6,
  "ai": "keep_distance",                  # chase | weave | keep_distance | charge | stationary | summoner
  "ai_params": {"range": 90, "fire_every": 2.2, "bullet_speed": 70, "bullet_dmg": 8},
  "tags": ["ranged"],
  "spawn": {"from_time": 60, "weight": 0.3, "max_alive": 12},
  "first_seen_banner": "SPITTERS APPROACH!",
}
```
### 4.2 Boss
```python
BOSSES["lich"] = {
  "id": "lich", "name": "THE LICH", "sprite": "boss", "hp": 15000, "speed": 28, "contact_dmg": 22, "xp": 80, "radius": 14,
  "phases": [
    {"hp_below": 1.0, "attack_every": 2.5, "patterns": ["ring14", "aimed5", "double_ring"], "summon": {"kind": "skel", "count": 6, "every": 7.5}},
    {"hp_below": 0.5, "speed_mul": 1.5, "attack_every": 1.7, "patterns": ["ring14", "aimed5", "double_ring"], "summon": {"kind": "skel", "count": 6, "every": 5.0}},
  ],
}
```
Patterns are named functions in `systems/boss.py` (`ring14`, `aimed5`, `double_ring`, ...). Add new ones there.

### 4.3 Mode, events, twists
```python
MODES["standard"] = {
  "id": "standard", "name": "STANDARD", "unlock": "default", "ends_on_boss": "lich",
  "events": [
     {"t": 40,  "type": "line", "kind": "bat", "count": 18, "banner": "BAT SWARM!"},
     {"t": 95,  "type": "ring", "kind": "skel", "count": 26, "radius": 178, "banner": "THEY SURROUND YOU!"},
     {"t": 150, "type": "line", "kind": "bat", "count": 14, "sides": 2, "banner": "BAT SWARM!"},
     {"t": 190, "type": "ring", "kind": "ooze", "count": 12, "extra": {"kind": "skel", "count": 14, "radius": 205}, "banner": "THEY SURROUND YOU!"},
     {"t": 240, "type": "boss", "boss": "lich"},
  ],
  "spawn_curve": {"base": 0.75, "linear": 0.02, "power": 1.6, "power_coef": 0.5, "boss_mul": 0.55},
  "hp_scale": {"per_second": 1/80},
}
MODES["infinity"] = {"id": "infinity", "name": "INFINITY", "unlock": "mode_win:standard", "round_seconds": 60, "boss_every": 5, "twist_every": 3, ...}
TWISTS["fast_round"] = {"id": "fast_round", "name": "FAST ROUND", "banner": "THEY MOVE FASTER!", "duration": 40, "enemy_speed_mul": 1.3}
TWISTS["swarm"] = {"id": "swarm", "name": "SWARM", "banner": "SWARM ROUND!", "duration": 40, "spawn_rate_mul": 2.0, "enemy_hp_mul": 0.5}
```
Event `type` values: `line`, `ring`, `boss`, `twist`, `spawn_burst`. Twist fields are multipliers and flags applied by the director (`enemy_speed_mul`, `enemy_hp_mul`, `spawn_rate_mul`, `darkness`, `no_regen`, `elite_chance`). Adding a new twist field needs a short code change in the director only.

## 5. Round twist ideas
FAST ROUND (speed up), SWARM (double spawn, half HP), ARMORED (HP up, XP up), DARKNESS (smaller visible light radius via the vignette), BLOOD MOON (elites appear), FROZEN GROUND (player slower, enemies unaffected), TREASURE ROUND (fewer enemies, bonus gems). Each shows a banner, an on-screen icon/timer, and a colour tint overlay that ends cleanly.

## 6. Pacing and balance guardrails
- Standard run target: approximately 20 minutes, with the finale boss appearing at 19:00 and continuous wave pressure through the late game. The gentle spawn/HP curves reduce early cap saturation and keep the 20-minute pacing playable. Tune after full-run human playtests; do not let milestone boss schedules overlap.
- Boss fight (Lich) should last about 25 to 45 s with a typical build. Never make a boss attack unavoidable: every pattern needs gaps and a visible telegraph (0.4 s minimum) for new attacks.
- New enemy types must have a clear counter (kiting, shields, priorities). No enemy should be un-hittable or off-screen-damaging.
- Hard caps: 150 enemies (+20 boss summons), enemy bullets <= 120 alive, particles <= 500.
- Introduce one new enemy or mechanic at a time; show a banner on first sight.
- Infinity must remain performant after 20+ minutes: stress-test with a bot for 20 simulated minutes and record frame time.

## 7. Files you own
`data/enemies.py`, `data/bosses.py`, `data/modes.py`, `systems/director.py`, `systems/boss.py`, enemy sprite additions in `art.py` (tell the integrator), tests for these. Touch `game.py`/`entities.py` only through agreed additive changes (e.g. new `Enemy` fields).

## 8. Acceptance criteria (examples)
- Standard mode reproduces today's events and numbers (sweep results within noise of the baseline).
- Each new enemy: appears at its configured time, respects `max_alive`, has a sprite, shadow, flash, and hooks fire (`on_enemy_spawn`, `on_kill`).
- Boss phases switch at the right HP thresholds and emit `on_boss_phase`.
- Infinity: round banner every 60 s, twist every 3rd round, boss every 5th round, score computed as defined, record saved through Role 1's API, run ends on death only.
- A 20-minute simulated Infinity run completes without exceptions or frame time above budget.
- Standard run advances through all six bosses in sequence and ends in victory when the Rift Stalker dies; scripted waves continue into the late game.

## 9. Testing
- Use the contract smoke test; add `tests/test_director.py` that fast-forwards `game.time` and asserts spawns/events at the right times (no rendering needed).
- Balance sweeps in the background (`nohup`), 3+ seeds per setting, random and sensible bots. Record results in the PR.
- Screenshots: each new enemy, each twist banner, the new boss phase.

## 10. Dependencies
- **Role 1**: `save.record_run`, `save.mark_enemy_seen`, `save.is_unlocked("modes", id)`; mode select and result screens read your `MODES` table.
- **Role 2**: reads enemy `tags`; supplies hooks you must not break; some skills may need enemy flags like `armored`.
- **Role 4**: touch/performance constraints, audio additions for bosses.

## 11. Pitfalls
- The context file notes: enemies more than 330 px away teleport back to a spawn ring. Keep that behaviour for chasers, but ranged/stationary enemies need their own rule.
- Boss targeting: the player's auto-aim prefers the boss (distance weighting). Keep that when adding multiple bosses (apply to all `boss` tag entities).
- Do not spawn on top of the player; keep spawns at about 200 px (off screen).
- Do not scale only quantity; the cap makes that pointless. Scale behaviour and HP.
- Remember the fixed 320x180 view: enemy bullets must be visible against the floor (use bright colours and at least 3x3 px).

## 12. Open questions for the integrator (assumptions in brackets)
1. Infinity entry: menu unlock, victory-screen continue, or both? [Both.]
2. When continuing Infinity after the final Standard boss, does the player keep all skills and HP? [Keep skills; restore 50 % HP; start at round 1 with the clock continuing.]
3. Do Infinity runs award meta gold at the standard rate? [Reduced rate as in 3.5.]

## 13. Skills to consult (Role 3)

Read the shared note in 00_SHARED_CONTRACT.md section 12 first (how to load or find skills).

Likely relevant skills (names from the repo catalog, UNVERIFIED; confirm before use):
- `game-ai`: enemy behaviours (chase, keep distance, charge, telegraphed attacks), boss patterns.
  Use it for: new enemy AI types and boss phase design.
- `roguelike`: difficulty curves, wave/event pacing, endless-mode escalation.
  Use it for: Infinity rounds, twists, scaling that stays fair.
- `game-feel`: telegraphs, warning flashes, impact feedback.
  Use it for: boss attack warnings (0.4 s minimum telegraph) and round banners.
- `pygame-core`: performance and loop guidance (the one skill known to be read).
  Use it for: keeping 150 enemies within the frame budget.

What to look for in them: how to make attacks readable and dodgeable; how to
escalate difficulty without just adding more enemies (the cap makes that pointless);
how to stress-test long sessions.

Rules: skill advice never overrides the enemy/boss/mode schemas (this file, section 4),
the caps (150 enemies, 120 enemy bullets, 500 particles) or the Standard finale
(Rift Stalker at the end of the approximately 20-minute sequence).

## 14. Starter prompt for your AI
> "I own Role 3 (enemies, bosses, modes, Infinity) of CRYPT RUSH. Read ../../../00_SHARED_CONTRACT.md, CRYPT_RUSH_CONTEXT.md and ROLE3_ENEMIES_BOSSES_MODES.md. Standard is an approximately 20-minute staged run with a Rift Stalker finale and recurring waves; Infinity remains endless with progressively tougher recurring bosses. Don't change shared formats without asking."

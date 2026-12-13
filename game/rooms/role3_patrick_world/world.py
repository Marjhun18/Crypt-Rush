from ...shared import *
from ...entities import *

from .enemy import Enemy
from .data.enemies import ENEMIES
from .data.bosses import BOSSES
from .data.modes import (MODES, TWISTS, infinity_boss_hp_multiplier,
                         standard_enemy_hp_multiplier, standard_event_due_time,
                         standard_spawn_rate)


def _move_wavering_chaser(enemy, dt, ux, uy, speed_mul=1.0, distance=0.0):
    params = enemy.ai_params
    sway = math.sin(enemy.t * params["weave_frequency"]) * params["weave_amplitude"]
    speed = enemy.speed * speed_mul
    enemy.x += (ux * speed - uy * sway + enemy.kx) * dt
    enemy.y += (uy * speed + ux * sway + enemy.ky) * dt


def _move_keep_distance(enemy, dt, ux, uy, speed_mul=1.0, distance=0.0):
    params = enemy.ai_params
    speed = enemy.speed * speed_mul
    desired = params["range"]
    if distance > desired + 10:
        mx, my = ux * speed, uy * speed
    elif distance < desired - 10:
        mx, my = -ux * speed, -uy * speed
    else:
        mx, my = -uy * speed * 0.35, ux * speed * 0.35
    enemy.x += (mx + enemy.kx) * dt
    enemy.y += (my + enemy.ky) * dt


ENEMY_AI = {
    "weave": _move_wavering_chaser,
    "chase": _move_wavering_chaser,
    "keep_distance": _move_keep_distance,
}

BANNER_COLORS = {"pink": PINK, "red": RED, "purple": PURPLE, "yellow": YELLOW,
                 "green": GREEN, "cyan": CYAN, "orange": ORANGE}


class WorldMixin:
    def new_run(self, start=True, mode="standard"):
        if mode not in MODES:
            raise ValueError("unknown game mode: %s" % mode)
        self.p = Player(self.save["meta"])
        self.enemies, self.bolts, self.ebul, self.gems = [], [], [], []
        self.parts, self.texts = [], []
        self.time = 0.0
        self.mode = mode
        self.infinity_round = 0
        self.next_infinity_round = 0.0
        self.standard_boss_index = -1
        self.standard_enemy_phase = 0
        self.world_index = 1
        self.standard_world_started_at = 0.0
        self.standard_next_boss_time = None
        self.bosses_killed = 0
        self.kills = 0
        self.spawn_acc = 0.0
        self.trauma = 0.0
        self.freeze = 0.0
        self.timescale = 1.0
        self.flash_t = 0.0
        self.done_events = set()
        self.seen_enemy_types = set()
        self.active_twist = None
        self.twist_timer = 0.0
        self.boss = None
        self.boss_queue = []
        self.boss_reward_pending = False
        self.boss_reward_active = False
        self.boss_reward_victory = False
        self.end_timer = None
        self.dying = False
        self.won = False
        self.banner = None
        self.nova_ring = None
        self.nova_id = 0
        self.blade_angle = 0.0
        self.pending = 0
        self.choices, self.sel = [], 0
        if start:
            self.audio.music("calm")
            self.set_state("play")

    def start_mode(self, mode):
        definition = MODES.get(mode)
        if definition is None:
            return False
        if definition.get("unlock") == "mode_win:standard" and self.save.get("wins", 0) < 1:
            return False
        self.new_run(start=True, mode=mode)
        return True

    def shift_standard_enemy_phase(self, phase_index):
        phases = MODES["standard"]["enemy_phases"]
        old_hp_mul = (phases[self.standard_enemy_phase - 1]["hp_mul"]
                      if self.standard_enemy_phase else 1.0)
        phase = phases[phase_index - 1]
        hp_ratio = phase["hp_mul"] / old_hp_mul
        self.standard_enemy_phase = phase_index
        next_world = next((world for world in MODES["standard"]["worlds"][1:]
                           if world["starts_at_boss_index"] == phase_index), None)
        if next_world and self.world_index != next_world["id"]:
            self.world_index = next_world["id"]
            self.standard_world_started_at = self.time
            for enemy in self.enemies:
                if enemy.kind != "boss" and not enemy.dead:
                    enemy.dead = True
            self.ebul.clear()
            self.show_banner("WORLD %d: %s" % (self.world_index, next_world["name"]),
                             ORANGE, 3.0)
        for enemy in self.enemies:
            if enemy.kind == "boss" or enemy.dead:
                continue
            enemy.maxhp *= hp_ratio
            enemy.hp *= hp_ratio

    def ring_pos(self, radius):
        a = random.uniform(0, 6.2832)
        return self.p.x + math.cos(a) * radius, self.p.y + math.sin(a) * radius

    def spawn_enemy(self, kind, x, y, boss_id=None):
        live_count = sum(not enemy.dead for enemy in self.enemies)
        cap = getattr(self, "max_enemies", MAX_ENEMIES)
        if kind != "boss" and live_count >= cap:
            return None
        if self.mode == "infinity":
            if kind == "boss":
                # Endless scaling keeps recurring bosses tougher at every return.
                hpm = infinity_boss_hp_multiplier(self.infinity_round)
                if boss_id in BOSSES:
                    hpm *= BOSSES[boss_id].get("hp_mul", 1.0)
            else:
                round_count = self.infinity_round
                if round_count <= 15:
                    hpm = 1.0 + 0.25 * round_count
                else:
                    hpm = 4.75 + 1.25 * (1 - math.exp(-(round_count - 15) / 20.0))
                hpm = min(MODES["infinity"]["hp_mul_cap"], hpm)
        else:
            hpm = 1.0 if kind == "boss" else standard_enemy_hp_multiplier(self.time)
            if kind == "boss" and boss_id:
                hpm = (MODES["standard"]["boss_hp_scale"] *
                       BOSSES[boss_id].get("hp_mul", 1.0))
            elif self.standard_enemy_phase:
                phase = MODES["standard"]["enemy_phases"][self.standard_enemy_phase - 1]
                hpm *= phase["hp_mul"]
        if kind != "boss" and self.active_twist:
            hpm *= self.active_twist.get("enemy_hp_mul", 1.0)
        e = Enemy(kind, x, y, hpm, boss_id=boss_id)
        self.enemies.append(e)
        definition = ENEMIES[kind]
        mark_enemy_seen(self.save, boss_id if kind == "boss" else kind)
        if kind not in self.seen_enemy_types and definition.get("first_seen_banner"):
            self.show_banner(definition["first_seen_banner"], ORANGE)
        self.seen_enemy_types.add(kind)
        self._emit_hook("on_enemy_spawn", enemy=e)
        return e

    def _emit_hook(self, name, **context):
        emit = getattr(self, "emit", None)
        if emit is not None:
            emit(name, game=self, **context)

    def pick_kind(self):
        t = self.time
        kinds, weights = [], []
        for enemy_id, definition in ENEMIES.items():
            spawn = definition["spawn"]
            if (enemy_id == "boss" or t < spawn["from_time"] or
                    spawn.get("world", 1) != self.world_index):
                continue
            maximum = spawn["max_alive"]
            if maximum is not None and sum(
                    not e.dead and e.kind == enemy_id for e in self.enemies) >= maximum:
                continue
            curve = spawn["weight"]
            if curve["curve"] == "floor_decay":
                weight = max(curve["floor"], curve["start"] - t / curve["duration"])
            elif curve["curve"] == "linear_ramp":
                weight = min(curve["maximum"],
                             (t - spawn["from_time"]) / curve["duration"] * curve["maximum"])
            elif curve["curve"] == "constant":
                weight = curve["value"]
            else:
                raise ValueError("unknown enemy spawn curve: %s" % curve["curve"])
            if self.mode == "standard" and self.standard_enemy_phase:
                phase = MODES["standard"]["enemy_phases"][self.standard_enemy_phase - 1]
                weight *= phase["spawn_weight_mul"].get(enemy_id, 1.0)
            if weight <= 0:
                continue
            kinds.append(enemy_id)
            weights.append(weight)
        if not kinds:
            return None
        return random.choices(kinds, weights)[0]

    def show_banner(self, text, col=YELLOW, dur=2.4):
        self.banner = [text, dur, col]

    def director(self, dt):
        if self.boss_reward_pending:
            return
        t = self.time
        if self.twist_timer > 0:
            self.twist_timer = max(0.0, self.twist_timer - dt)
            if self.twist_timer == 0:
                self.active_twist = None
        if self.end_timer is not None:
            return
        if self.mode == "infinity":
            self.update_infinity_round()
            self.spawn_queued_boss()
            inf = MODES["infinity"]
            rate = 1.0 + 0.12 * self.infinity_round
        else:
            rate = standard_spawn_rate(t)
        if self.boss:
            # Let the boss fight breathe: no ordinary spawn waves while one
            # is alive. Waves whose timer expires during the encounter are
            # intentionally skipped so they cannot burst in after the reward.
            if self.mode == "standard":
                for event in MODES["standard"]["events"]:
                    if (event.get("type") != "boss" and
                            event.get("world", self.world_index) == self.world_index and
                            standard_event_due_time(event, self.standard_world_started_at) <= t):
                        self.done_events.add(event["id"])
            return
        if self.active_twist:
            rate *= self.active_twist.get("spawn_rate_mul", 1.0)
        if self.mode == "infinity":
            rate = min(inf["spawn_rate_cap"], rate)
        self.spawn_acc += rate * dt
        while self.spawn_acc >= 1.0:
            self.spawn_acc -= 1.0
            if sum(not enemy.dead for enemy in self.enemies) < getattr(self, "max_enemies", MAX_ENEMIES):
                kind = self.pick_kind()
                if kind is not None:
                    self.spawn_enemy(kind, *self.ring_pos(200))
        if self.mode == "standard":
            events = MODES["standard"]["events"]
            for event in events:
                event_id = event["id"]
                event_time = standard_event_due_time(event, self.standard_world_started_at)
                if (event.get("world", self.world_index) != self.world_index or
                        (event.get("type") == "boss" and
                         (self.boss is not None or
                          (self.standard_next_boss_time is not None and
                           t < self.standard_next_boss_time)))):
                    continue
                if t >= event_time and event_id not in self.done_events:
                    self.done_events.add(event_id)
                    self.run_event(event)

    def update_infinity_round(self):
        config = MODES["infinity"]
        while self.time >= self.next_infinity_round:
            self.infinity_round += 1
            self.next_infinity_round += config["round_seconds"]
            round_no = self.infinity_round
            banner_parts = ["ROUND %d" % round_no]
            if round_no % config["twist_every"] == 0:
                twist_ids = config["twists"]
                twist_id = twist_ids[(round_no // config["twist_every"] - 1) % len(twist_ids)]
                self.start_twist(twist_id, show_banner=False)
                banner_parts.append(TWISTS[twist_id]["name"])
            if round_no % config["boss_every"] == 0:
                boss_ids = tuple(BOSSES)
                boss_id = boss_ids[(round_no // config["boss_every"] - 1) % len(boss_ids)]
                boss = BOSSES[boss_id]
                banner_parts.append("BOSS: " + boss["name"])
                self.boss_queue.append(boss_id)
            self.show_banner(" ".join(banner_parts), YELLOW)

    def spawn_queued_boss(self):
        if self.boss or not self.boss_queue or self.boss_reward_pending:
            return
        live_count = sum(not enemy.dead for enemy in self.enemies)
        cap = getattr(self, "max_enemies", MAX_ENEMIES)
        if live_count >= cap + 20:
            regulars = [enemy for enemy in self.enemies
                        if not enemy.dead and enemy.kind != "boss"]
            if not regulars:
                return
            regular = max(regulars, key=lambda enemy: math.hypot(
                enemy.x - self.p.x, enemy.y - self.p.y))
            regular.dead = True
        boss_id = self.boss_queue.pop(0)
        boss = BOSSES[boss_id]
        self.boss = self.spawn_enemy(boss["enemy_kind"], *self.ring_pos(150),
                                     boss_id=boss_id)
        self.pending += 1

    def start_twist(self, twist_id, show_banner=True):
        twist = TWISTS[twist_id]
        self.active_twist = twist
        self.twist_timer = twist["duration"]
        color = BANNER_COLORS.get(twist.get("banner_color"), YELLOW)
        if show_banner:
            self.show_banner(twist["banner"], color)

    def continue_infinity(self):
        if (self.state != "victory" or self.mode != "standard" or
                not self.result.get("won", False)):
            return False
        self.mode = "infinity"
        self.won = False
        self.dying = False
        self.end_timer = None
        self.timescale = 1.0
        self.freeze = 0.0
        self.ebul.clear()
        self.boss = None
        self.p.hp = self.p.maxhp * 0.5
        self.infinity_round = 0
        self.next_infinity_round = self.time
        self.bosses_killed = len(MODES["standard"]["boss_sequence"])
        self.active_twist = None
        self.twist_timer = 0.0
        self.set_state("play")
        self.audio.music("calm")
        return True

    def run_event(self, event):
        if event["type"] == "twist":
            self.start_twist(event["twist"])
            return
        color = BANNER_COLORS[event.get("banner_color", "red")]
        self.show_banner(event["banner"], color, event.get("banner_duration", 2.4))
        if event["type"] == "line":
            self._spawn_line(event)
        elif event["type"] == "ring":
            self._spawn_ring(event["kind"], event["count"], event["radius"])
            extra = event.get("extra")
            if extra:
                self._spawn_ring(extra["kind"], extra["count"], extra["radius"], extra.get("phase", 0))
        elif event["type"] == "boss":
            boss_id = event.get("boss_id", ENEMIES[event["boss"]].get("boss_id"))
            self.standard_boss_index = MODES["standard"]["boss_sequence"].index(boss_id)
            self.standard_next_boss_time = None
            self.boss = self.spawn_enemy(event["boss"], *self.ring_pos(event["spawn_radius"]),
                                         boss_id=boss_id)
            self.audio.play("boss")
            self.audio.music("boss")
            self.trauma = 1.0
    def _spawn_line(self, event):
        p = self.p
        sides = event.get("sides", 1)
        count = event["count"]
        center = event.get("offset_center", (count - 1) / 2)
        for side in range(sides):
            angle = random.uniform(0, 6.2832) + side * math.pi
            cx = p.x + math.cos(angle) * event["spawn_radius"]
            cy = p.y + math.sin(angle) * event["spawn_radius"]
            for i in range(count):
                offset = (i - center) * event["spacing"]
                x = cx - math.sin(angle) * offset
                y = cy + math.cos(angle) * offset
                self.spawn_enemy(event["kind"], x, y)

    def _spawn_ring(self, kind, count, radius, phase=0):
        p = self.p
        for i in range(count):
            angle = (i + phase) / count * 6.2832
            self.spawn_enemy(kind, p.x + math.cos(angle) * radius,
                             p.y + math.sin(angle) * radius)

    def burst(self, x, y, color, n, speed, life, size=1):
        for _ in range(n):
            a = random.uniform(0, 6.2832)
            s = random.uniform(0.25, 1.0) * speed
            lf = life * random.uniform(0.6, 1.0)
            self.parts.append([x, y, math.cos(a) * s, math.sin(a) * s, lf, lf, color, size])
        if len(self.parts) > 500:
            del self.parts[:len(self.parts) - 500]

    def float_text(self, x, y, s, color=WHITE):
        if len(self.texts) < 40:
            self.texts.append([x, y, s, color, 0.6])

    def hurt_enemy(self, e, dmg, kx, ky, crit=False):
        if e.dead:
            return
        e.hp -= dmg
        e.flash = 0.08
        k = 0.12 if e.kind == "boss" else 1.0
        e.kx += kx * k
        e.ky += ky * k
        self.float_text(e.x, e.y - e.r - 2, str(int(dmg)), YELLOW if crit else WHITE)
        self.audio.play("hit")
        if e.hp <= 0:
            self.kill_enemy(e)

    def kill_enemy(self, e):
        e.dead = True
        self.kills += 1
        self._emit_hook("on_kill", enemy=e)
        self.audio.play("kill")
        col = {"bat": PURPLE, "skel": WHITE, "ooze": GREEN,
               "shooter": ORANGE, "bone_splinter": BROWN, "bone_fragment": WHITE,
               "mire_wisp": GREEN, "cinder_husk": ORANGE, "boss": PINK, "wraith": CYAN,
               "crypt_hound": BROWN, "ember_adept": ORANGE}.get(e.kind, WHITE)
        self.burst(e.x, e.y, col, 14 if e.kind != "boss" else 70, 90 if e.kind != "boss" else 160, 0.5, 2 if e.kind == "boss" else 1)
        self.trauma = min(1.0, self.trauma + (0.05 if e.kind != "boss" else 1.0))

        # Gem drop: not guaranteed, higher tier = lower chance
        if e.kind != "boss":
            xp_val = e.xp
            # Base drop chance decreases with gem tier: tier0(1xp)=70%, tier1(2-3xp)=55%, tier2(5xp)=35%
            if xp_val <= 1:
                drop_chance = 0.70
            elif xp_val <= 3:
                drop_chance = 0.55
            else:  # 5+
                drop_chance = 0.35
            # Also reduce chance when many enemies alive (prevents OP gem floods)
            live_count = sum(1 for en in self.enemies if not en.dead)
            if live_count > 30:
                drop_chance *= 0.6
            elif live_count > 15:
                drop_chance *= 0.8

            if random.random() < drop_chance:
                kind = "xp"
                if random.random() < 0.012:
                    kind = "heal"
                # When dropping, bias toward lower tiers: 60% same tier, 30% one lower, 10% two lower
                roll = random.random()
                if roll < 0.6:
                    final_xp = xp_val
                elif roll < 0.9 and xp_val > 1:
                    final_xp = max(1, xp_val - 1)
                else:
                    final_xp = max(1, xp_val - 2)
                self.gems.append(Gem(e.x + random.uniform(-2, 2), e.y + random.uniform(-2, 2), final_xp, kind))
                if len(self.gems) > 260:
                    old = self.gems.pop(0)
                    if old.kind == "xp":
                        self.gain_xp(old.val)
        else:
            # Boss always drops a big gem
            self.gems.append(Gem(e.x + random.uniform(-2, 2), e.y + random.uniform(-2, 2), e.xp, "xp"))
            if len(self.gems) > 260:
                old = self.gems.pop(0)
                if old.kind == "xp":
                    self.gain_xp(old.val)

        split = ENEMIES[e.kind].get("split_on_death")
        if split:
            live_count = sum(not enemy.dead for enemy in self.enemies)
            room = max(0, getattr(self, "max_enemies", MAX_ENEMIES) - live_count)
            child_count = min(split["count"], room)
            for index in range(child_count):
                angle = index * math.pi * 2 / max(1, child_count)
                child = self.spawn_enemy(
                    split["kind"], e.x + math.cos(angle) * 10,
                    e.y + math.sin(angle) * 10,
                )
                child.hp *= split.get("child_hp_mul", 1.0)
                child.maxhp *= split.get("child_hp_mul", 1.0)

        if e.kind == "boss":
            mark_boss_defeated(self.save, e.boss_id)
            if self.mode == "infinity":
                self.bosses_killed += 1
                if self.boss is e:
                    self.boss = next((other for other in self.enemies
                                      if other.kind == "boss" and not other.dead), None)
            else:
                next_index = self.standard_boss_index + 1
                sequence = MODES["standard"]["boss_sequence"]
                if next_index >= len(sequence):
                    # The finale ends the run directly. A skill reward after
                    # victory cannot be used and should not interrupt the win.
                    self.boss = None
                    self.boss_reward_pending = False
                    self.boss_reward_victory = False
                    self.win_sequence()
                    return
                else:
                    self.standard_boss_index = next_index
                    self.shift_standard_enemy_phase(next_index)
                    self.standard_next_boss_time = self.time + MODES["standard"]["next_boss_delay"]
                    self.boss = None
                    if not any(world.get("starts_at_boss_index") == next_index
                               for world in MODES["standard"]["worlds"]):
                        self.show_banner("THE CRYPT SHIFTS!", PURPLE, 3.0)
            self.boss = None
            self.boss_reward_pending = True

    def win_sequence(self):
        self.won = True
        self.end_timer = 2.4
        self.timescale = 0.35
        self.freeze = 0.25
        self.flash_t = 0.7
        self.ebul.clear()
        for e in self.enemies:
            if e.kind != "boss" and not e.dead:
                e.dead = True
                self.burst(e.x, e.y, WHITE, 6, 80, 0.5)
        self.audio.play("win")

    def gain_xp(self, v):
        p = self.p
        p.xp += v * p.xp_mult
        while p.xp >= p.need:
            p.xp -= p.need
            p.level += 1
            p.need = need_xp(p.level)
            self.pending += 1

    def hurt_player(self, dmg, ux=0.0, uy=0.0):
        p = self.p
        if p.iframes > 0 or self.dying:
            return
        p.hp -= dmg
        p.iframes = 0.6
        self.trauma = min(1.0, self.trauma + 0.55)
        self.freeze = 0.07
        self.burst(p.x, p.y, RED, 12, 70, 0.5)
        self.float_text(p.x, p.y - 12, "-%d" % dmg, RED)
        self.audio.play("hurt")
        if p.hp <= 0:
            self.player_down()

    def player_down(self, force=False):
        p = self.p
        if p.revive and not force:
            p.revive = False
            p.hp = p.maxhp * 0.5
            p.iframes = 2.5
            for e in self.enemies:
                d = math.hypot(e.x - p.x, e.y - p.y)
                if d < 150:
                    self.hurt_enemy(e, 60, (e.x - p.x) / (d or 1) * 260, (e.y - p.y) / (d or 1) * 260)
            self.nova_ring = [0.0, 150.0, -1]
            self.show_banner("SECOND LIFE!", CYAN)
            self.audio.play("levelup")
            self.trauma = 1.0
            self.flash_t = 0.4
            return
        self.dying = True
        self.end_timer = 1.5
        self.timescale = 0.3
        self.burst(p.x, p.y, RED, 40, 120, 0.8, 2)
        self.audio.play("lose")

    def finish(self, won):
        s = self.save
        infinity = self.mode == "infinity"
        old_record = s["records"].get(self.mode, {})
        if infinity:
            gold = self.kills // 5 + self.infinity_round * 10
            score = int(self.time) + self.kills + 250 * self.bosses_killed + 50 * self.infinity_round
            run_record = {"best_time": int(self.time), "best_kills": self.kills,
                          "best_score": score, "best_round": self.infinity_round}
        else:
            gold = self.kills // 4 + int(self.time / 6) + (100 if won else 0)
            score = int(self.time) + self.kills + 250 * self.bosses_killed
            new_time = self.time > s["best_time"]
            new_kills = self.kills > s["best_kills"]
            fastest = self.time if won and (s["fastest_win"] <= 0 or self.time < s["fastest_win"]) else s["fastest_win"]
            run_record = {"best_time": max(s["best_time"], self.time),
                          "best_kills": max(s["best_kills"], self.kills),
                          "best_score": max(old_record.get("best_score", 0), score),
                          "wins": s["wins"] + int(bool(won)), "fastest_win": fastest}
        # record_run consumes per-run values; passing accumulated bests here
        # silently left wins and Infinity scores at zero.
        run_record.update(time=self.time, kills=self.kills, won=bool(won))
        if infinity:
            run_record.update(score=score, round=self.infinity_round)
        else:
            run_record["score"] = score
        new_time = run_record.get("best_time", 0) > old_record.get("best_time", 0)
        new_kills = run_record.get("best_kills", 0) > old_record.get("best_kills", 0)
        new_score = score > old_record.get("best_score", 0) if infinity else False
        new_round = self.infinity_round > old_record.get("best_round", 0) if infinity else False
        s["gold"] += gold
        record_run(s, self.mode, run_record)
        write_save(s)
        self.result = dict(won=won, mode=self.mode, gold=gold, time=self.time, kills=self.kills, level=self.p.level,
                           new_time=new_time, new_kills=new_kills)
        if infinity:
            self.result.update(round=self.infinity_round, score=score, bosses_killed=self.bosses_killed,
                               new_score=new_score, new_round=new_round)
        self.audio.music("calm")
        self.set_state("victory" if won else "gameover")

    def update_enemies(self, dt):
        p = self.p
        speed_mul = self.active_twist.get("enemy_speed_mul", 1.0) if self.active_twist else 1.0
        if self.mode == "standard" and self.standard_enemy_phase:
            phases = MODES["standard"]["enemy_phases"]
            phase = phases[min(self.standard_enemy_phase, len(phases)) - 1]
            speed_mul *= phase["speed_mul"]
        if self.mode == "infinity":
            speed_mul = min(MODES["infinity"]["speed_mul_cap"],
                            speed_mul * (1.0 + 0.02 * self.infinity_round))
        for e in self.enemies:
            if e.dead:
                continue
            e.t += dt
            if e.flash > 0:
                e.flash -= dt
            if e.orb_cd > 0:
                e.orb_cd -= dt
            dx, dy = p.x - e.x, p.y - e.y
            d = math.hypot(dx, dy) or 1.0
            ux, uy = dx / d, dy / d
            if abs(dx) > 2:
                e.face = 1 if dx > 0 else -1
            if e.ai == "boss":
                self.boss_ai(e, dt, ux, uy, d, speed_mul)
            elif e.ai == "charger":
                self.update_charger(e, dt, ux, uy, speed_mul)
            elif e.ai == "healer":
                self.update_healer(e, dt, ux, uy, speed_mul, d)
            elif e.ai == "exploder":
                self.update_exploder(e, dt, ux, uy, speed_mul, d)
            else:
                ENEMY_AI[e.ai](e, dt, ux, uy, speed_mul, d)
                if e.ai == "keep_distance":
                    self.update_shooter(e, dt, ux, uy)
                if d > 330:
                    e.x, e.y = self.ring_pos(200)
            decay = max(0.0, 1 - 9 * dt)
            e.kx *= decay
            e.ky *= decay
            if not e.dead and d < e.r + 4:
                self.hurt_player(e.dmg, ux, uy)

    def update_healer(self, e, dt, ux, uy, speed_mul, distance):
        params = e.ai_params
        if e.telegraph_timer > 0:
            e.telegraph_timer = max(0.0, e.telegraph_timer - dt)
            if e.telegraph_timer == 0:
                self.heal_nearby_enemies(e, params)
            return
        _move_keep_distance(e, dt, ux, uy, speed_mul, distance)
        if distance > 330:
            e.x, e.y = self.ring_pos(200)
        e.fire_timer -= dt
        if e.fire_timer <= 0:
            e.fire_timer = max(0.0, params["heal_every"] - params["telegraph"])
            e.telegraph_timer = params["telegraph"]
            e.telegraph_shape = "ring"
            e.telegraph_range = params["heal_radius"]

    def update_exploder(self, e, dt, ux, uy, speed_mul, distance):
        params = e.ai_params
        if e.telegraph_timer > 0:
            e.telegraph_timer = max(0.0, e.telegraph_timer - dt)
            if e.telegraph_timer == 0:
                dx, dy = self.p.x - e.x, self.p.y - e.y
                distance = math.hypot(dx, dy)
                if distance <= params["blast_radius"]:
                    scale = distance or 1.0
                    self.hurt_player(params["blast_damage"], dx / scale, dy / scale)
                self.burst(e.x, e.y, ORANGE, 26, 82, 0.45, 2)
                self.kill_enemy(e)
            return
        _move_wavering_chaser(e, dt, ux, uy, speed_mul, distance)
        if distance > 330:
            e.x, e.y = self.ring_pos(200)
        elif distance <= params["trigger_range"]:
            e.telegraph_timer = params["telegraph"]
            e.telegraph_shape = "ring"
            e.telegraph_range = params["blast_radius"]

    def heal_nearby_enemies(self, healer, params):
        radius = params["heal_radius"]
        targets = [enemy for enemy in self.enemies
                   if enemy is not healer and not enemy.dead and enemy.kind != "boss"
                   and enemy.hp < enemy.maxhp
                   and math.hypot(enemy.x - healer.x, enemy.y - healer.y) <= radius]
        targets.sort(key=lambda enemy: enemy.hp / enemy.maxhp)
        for enemy in targets[:params["max_targets"]]:
            healed = min(params["heal_amount"], enemy.maxhp - enemy.hp)
            if healed < 1:
                continue
            enemy.hp += healed
            enemy.flash = 0.08
            self.float_text(enemy.x, enemy.y - enemy.r - 2,
                            "+%d" % int(round(healed)), GREEN)
            self.burst(enemy.x, enemy.y, GREEN, 3, 24, 0.25)

    def update_shooter(self, e, dt, ux, uy):
        params = e.ai_params
        if e.telegraph_timer > 0:
            e.telegraph_timer = max(0.0, e.telegraph_timer - dt)
            if e.telegraph_timer == 0:
                count = params.get("bullet_count", 1)
                spread = params.get("bullet_spread", 0.0)
                for i in range(count):
                    angle = e.telegraph_angle + (i - (count - 1) / 2) * spread
                    self.enemy_bullet(e.x, e.y, angle, params["bullet_speed"],
                                      params["bullet_life"], params["bullet_dmg"],
                                      params.get("bullet_kind", "spit"))
            return
        e.fire_timer -= dt
        if e.fire_timer <= 0:
            e.fire_timer = max(0.0, params["fire_every"] - params["telegraph"])
            e.telegraph_timer = params["telegraph"]
            e.telegraph_angle = math.atan2(uy, ux)
            e.telegraph_range = params["range"] + 12

    def update_charger(self, e, dt, ux, uy, speed_mul):
        params = e.ai_params
        if e.charge_timer > 0:
            e.charge_timer = max(0.0, e.charge_timer - dt)
            e.telegraph_timer = e.charge_timer
            if e.charge_timer == 0:
                e.charge_active = 0.38
        if e.charge_active > 0:
            e.charge_active = max(0.0, e.charge_active - dt)
            e.x += math.cos(e.charge_angle) * e.charge_speed * dt
            e.y += math.sin(e.charge_angle) * e.charge_speed * dt
            return
        ENEMY_AI["chase"](e, dt, ux, uy, speed_mul)
        if e.charge_timer == 0:
            e.atk -= dt
            if e.atk <= 0:
                e.atk = params["charge_every"]
                e.charge_angle = math.atan2(uy, ux)
                e.charge_speed = e.speed * speed_mul * params["charge_speed_mul"]
                e.charge_timer = params["charge_warn"]
                e.telegraph_timer = e.charge_timer
                e.telegraph_angle = e.charge_angle
                e.telegraph_range = 110

    def boss_ai(self, e, dt, ux, uy, d, speed_mul=1.0):
        boss = BOSSES[e.boss_id]
        hp_frac = e.hp / e.maxhp
        phase_index = 0
        for i, phase in enumerate(boss["phases"][1:], 1):
            if hp_frac < phase["hp_below"]:
                phase_index = i
        if phase_index != e.phase:
            e.phase = phase_index
            self._emit_hook("on_boss_phase", boss=e, phase=phase_index + 1)
        phase = boss["phases"][phase_index]
        sp = e.speed * phase.get("speed_mul", 1.0) * speed_mul
        if e.charge_timer > 0:
            e.charge_timer = max(0.0, e.charge_timer - dt)
            e.telegraph_timer = e.charge_timer
            if e.charge_timer == 0:
                e.charge_active = 0.42
        elif e.charge_active > 0:
            e.charge_active = max(0.0, e.charge_active - dt)
        if e.charge_active > 0:
            mx = math.cos(e.charge_angle) * e.charge_speed
            my = math.sin(e.charge_angle) * e.charge_speed
        elif d > 70:
            mx, my = ux * sp, uy * sp
        else:
            mx, my = -uy * sp * 0.9, ux * sp * 0.9
        e.x += (mx + e.kx) * dt
        e.y += (my + e.ky) * dt
        if e.pending_attack:
            e.attack_warn_timer = max(0.0, e.attack_warn_timer - dt)
            e.telegraph_timer = e.attack_warn_timer
            if e.attack_warn_timer == 0:
                pattern = e.pending_attack
                e.pending_attack = None
                self._boss_attack(pattern, e, ux, uy, sp)
                self.audio.play("nova")
        else:
            e.atk -= dt
            if e.atk <= 0:
                e.atk = phase["attack_every"]
                pattern = phase["patterns"][e.pat % len(phase["patterns"])]
                e.pat += 1
                warned_attacks = {
                    "ring14": ("RING OF FIRE!", RED, "ring", 62, 0.65),
                    "aimed5": ("AIMED VOLLEY!", ORANGE, "line", 150, 0.65),
                    "double_ring": ("DOUBLE RING!", RED, "ring", 70, 0.7),
                    "bone_barrage": ("BONE BARRAGE!", WHITE, "ring", 52, 0.7),
                    "bone_spam": ("BONE VOLLEY!", WHITE, "line", 142, 0.7),
                    "silk_fan": ("SILK FAN!", PINK, "line", 150, 0.7),
                    "silk_cross": ("SILK CROSS!", PINK, "cross", 76, 0.7),
                    "cinder_wave": ("CINDER WAVE!", ORANGE, "ring", 58, 0.75),
                    "cinder_spiral": ("CINDER SPIRAL!", ORANGE, "ring", 64, 0.75),
                    "cinder_spam": ("EMBER BARRAGE!", ORANGE, "line", 150, 0.7),
                    "fire_spiral": ("FIRE SPIRAL!", RED, "ring", 64, 0.75),
                    "mire_spray": ("MIRE SPRAY!", GREEN, "line", 120, 0.7),
                    "mire_bloom": ("MIRE BLOOM!", GREEN, "ring", 66, 0.7),
                    "rift_cross": ("RIFT CROSS!", CYAN, "cross", 62, 0.7),
                    "rift_spiral": ("RIFT SPIRAL!", CYAN, "ring", 70, 0.7),
                    "fire_orbs": ("INFERNO ORBS!", ORANGE, "ring", 80, 0.8),
                    "bone_orbs": ("GRAVE ORBS!", WHITE, "ring", 78, 0.75),
                }
                if pattern in warned_attacks:
                    e.pending_attack = pattern
                    _banner, _color, _shape, _reach, warning = warned_attacks[pattern]
                    e.attack_warn_timer = warning
                    e.telegraph_timer = e.attack_warn_timer
                    e.telegraph_angle = math.atan2(uy, ux)
                    banner, color, shape, reach, warning = warned_attacks[pattern]
                    e.telegraph_shape = shape
                    e.telegraph_range = reach
                    self.show_banner(banner, color, warning)
                else:
                    self._boss_attack(pattern, e, ux, uy, sp)
                    self.audio.play("nova")
        summon = phase.get("summon")
        if summon:
            e.atk2 -= dt
            if e.atk2 <= 0:
                e.atk2 = summon["every"]
                for i in range(summon["count"]):
                    a = i / summon["count"] * 6.2832
                    if sum(not enemy.dead for enemy in self.enemies) < getattr(self, "max_enemies", MAX_ENEMIES) + 20:
                        self.spawn_enemy(summon["kind"], e.x + math.cos(a) * 24,
                                         e.y + math.sin(a) * 24)
                self.burst(e.x, e.y, PURPLE, 24, 100, 0.5)

    def _boss_attack(self, pattern, e, ux, uy, speed):
        if pattern in ("fire_spiral", "cinder_spiral", "rift_spiral"):
            color_kind = {"fire_spiral": "ember", "cinder_spiral": "ember",
                          "rift_spiral": "rift"}[pattern]
            arms, steps = {"fire_spiral": (3, 8), "cinder_spiral": (3, 7),
                           "rift_spiral": (4, 7)}[pattern]
            base = random.uniform(0, math.tau)
            turn = {"fire_spiral": 0.72, "cinder_spiral": 1.0,
                    "rift_spiral": 1.2}[pattern]
            for arm in range(arms):
                for step in range(steps):
                    angle = base + arm * math.tau / arms + step * (0.20 if arms == 2 else 0.28)
                    spin = turn if (arm + step) % 2 == 0 else -turn
                    base_speed = 54 if pattern == "fire_spiral" else 45 if pattern == "cinder_spiral" else 60
                    self.boss_bullet(e, angle, base_speed + step * 5, 9, color_kind, spin)
        elif pattern == "bone_spam":
            base = math.atan2(uy, ux)
            for burst in (-0.2, 0.0, 0.2):
                for i in range(-2, 3):
                    self.boss_bullet(e, base + burst + i * 0.12,
                                     76 + abs(i) * 9, 9, "bone")
        elif pattern == "fire_orbs":
            base = math.atan2(uy, ux)
            # Slow, oversized fireballs force a route change but leave room
            # between lanes; faster cinder shots fill the gaps in phase two.
            for i in range(-2, 3):
                self.boss_bullet(e, base + i * 0.32, 42 + abs(i) * 5,
                                 18, "large")
        elif pattern == "bone_orbs":
            offset = random.uniform(0, math.tau)
            for i in range(7):
                self.boss_bullet(e, offset + i * math.tau / 7, 48 + (i % 2) * 8,
                                 17, "large")
        elif pattern == "silk_cross":
            base = math.atan2(uy, ux)
            for axis in (base, base + math.pi / 2):
                for i in range(-2, 3):
                    self.boss_bullet(e, axis + i * 0.17, 64 + abs(i) * 5,
                                     8, "silk")
        elif pattern == "cinder_spam":
            base = math.atan2(uy, ux)
            for burst in (-0.17, 0.0, 0.17):
                for i in range(-2, 3):
                    self.boss_bullet(e, base + burst + i * 0.115,
                                     66 + abs(i) * 8, 9, "ember")
        elif pattern == "mire_bloom":
            offset = random.uniform(0, math.tau)
            for petal in range(3):
                for i in range(8):
                    self.boss_bullet(e, offset + petal * 0.16 + i * math.tau / 8,
                                     48 + petal * 12, 8, "mire")
        elif pattern == "bone_barrage":
            offset = random.uniform(0, 6.2832)
            for i in range(8):
                self.boss_bullet(e, offset + i * 6.2832 / 8,
                                 62 if i % 2 == 0 else 92, 10, "bone")
        elif pattern == "silk_fan":
            base = math.atan2(uy, ux)
            for i in range(-3, 4):
                self.boss_bullet(e, base + i * 0.18, 58, 8, "silk")
        elif pattern == "cinder_wave":
            offset = random.uniform(0, 6.2832)
            for i in range(12):
                self.boss_bullet(e, offset + i * 6.2832 / 12,
                                 48 if i % 2 else 76, 10)
        elif pattern == "mire_spray":
            base = math.atan2(uy, ux)
            for i in range(-4, 5):
                self.boss_bullet(e, base + i * 0.12, 48 + (i % 2) * 10, 9)
        elif pattern == "rift_cross":
            offset = math.atan2(uy, ux) + random.uniform(-0.25, 0.25)
            for i in range(4):
                angle = offset + i * math.pi / 2
                self.boss_bullet(e, angle, 72, 10)
                self.boss_bullet(e, angle + math.pi / 24, 92, 8)
        elif pattern == "ring14":
            offset = random.uniform(0, 6.28)
            for i in range(14):
                self.boss_bullet(e, offset + i * 6.2832 / 14, 62)
        elif pattern == "aimed5":
            base = math.atan2(uy, ux)
            for i in range(-2, 3):
                self.boss_bullet(e, base + i * 0.22, 85)
        elif pattern == "double_ring":
            offset = random.uniform(0, 6.28)
            for i in range(10):
                self.boss_bullet(e, offset + i * 6.2832 / 10, 50)
                self.boss_bullet(e, offset + i * 6.2832 / 10 + 0.3, 80)
        elif pattern == "charge":
            e.charge_angle = math.atan2(uy, ux)
            e.charge_speed = speed * 3.4
            e.charge_timer = 0.55
            e.telegraph_timer = 0.55
            e.telegraph_angle = e.charge_angle
            e.telegraph_range = 100
            self.show_banner("%s CHARGES!" % BOSSES[e.boss_id]["name"], RED, 0.55)
        else:
            raise ValueError("unknown boss attack pattern: %s" % pattern)

    def enemy_bullet(self, x, y, angle, speed, life, damage, kind, spin=0.0):
        if len(self.ebul) >= 120:
            return
        self.ebul.append([x, y, math.cos(angle) * speed, math.sin(angle) * speed,
                          life, damage, kind, spin])

    def boss_bullet(self, e, a, speed, damage=12, kind="boss", spin=0.0):
        self.enemy_bullet(e.x, e.y, a, speed, 6.0, damage, kind, spin)

    def update_bullets(self, dt):
        p = self.p
        for b in self.ebul:
            spin = b[7] if len(b) > 7 else 0.0
            if spin:
                angle = spin * dt
                vx, vy = b[2], b[3]
                b[2] = vx * math.cos(angle) - vy * math.sin(angle)
                b[3] = vx * math.sin(angle) + vy * math.cos(angle)
            b[0] += b[2] * dt
            b[1] += b[3] * dt
            b[4] -= dt
            radius = 10 if len(b) > 6 and b[6] == "large" else 6
            if (b[0] - p.x) ** 2 + (b[1] - p.y) ** 2 < radius * radius:
                b[4] = 0
                self.hurt_player(b[5])
        self.ebul = [b for b in self.ebul if b[4] > 0]

    def update_gems(self, dt):
        p = self.p
        keep = []
        mag2 = p.magnet ** 2
        for g in self.gems:
            dx, dy = p.x - g.x, p.y - g.y
            d2 = dx * dx + dy * dy
            if g.pull > 0 or d2 < mag2:
                g.pull = min(g.pull + 500 * dt, 260)
                d = math.sqrt(d2) or 1.0
                g.x += dx / d * g.pull * dt
                g.y += dy / d * g.pull * dt
            if d2 < 49 and not self.dying:
                if g.kind == "heal":
                    p.hp = min(p.maxhp, p.hp + 20)
                    self.float_text(p.x, p.y - 12, "+20", GREEN)
                    self.audio.play("levelup")
                else:
                    self.gain_xp(g.val)
                    self.audio.play("gem")
                continue
            keep.append(g)
        self.gems = keep

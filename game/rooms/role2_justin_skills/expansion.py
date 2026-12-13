"""Room 4-assisted additions to Role 2 skills and world pickups.

Keeps the established offer/effect API intact while adding hook-like behaviors
in a dedicated mixin so existing level-up offer code stays untouched.
"""
import math
import random

import pygame

from ...shared import *
from ...entities import Bolt, Gem
from .content import SKILLS, UP_BY_KEY


EXPANSION_IDS = frozenset((
    "arc", "frost", "ward", "meteor", "echo", "siphon", "scavenge",
    "laststand", "eye", "error404",
))
EYE_EVOLUTIONS = {
    "eye_red": {"key": "eye_red", "name": "RED EYE", "col": (255, 70, 70),
                "desc": "PIERCING LASER / SLOW FIRE", "branch": "red"},
    "eye_purple": {"key": "eye_purple", "name": "RIFT EYE", "col": (190, 100, 255),
                   "desc": "WIDE PURPLE SLASHES", "branch": "purple"},
    "eye_amber": {"key": "eye_amber", "name": "DREAD EYE", "col": (255, 190, 55),
                  "desc": "PULSING KNOCKBACK RINGS", "branch": "amber"},
}
PICKUP_COLORS = {
    "veil": (160, 130, 255), "aegis": (90, 190, 255),
    "haste": (255, 230, 90), "frenzy": (255, 88, 82),
    "magnet": (100, 235, 220), "mend": (100, 240, 135),
}
BUFFS = {"haste": ("speed", 1.32, 8.0),
         "frenzy": ("dmg_mult", 1.35, 8.0),
         "magnet": ("magnet", 4.0, 9.0)}


def _skill_card(key, name, desc, color):
    return {"key": key, "name": name, "desc": desc, "max": 1,
            "col": color, "fn": None, "kind": "evolution",
            "level_from": 0, "level_to": 1}


class ExpansionMixin:
    """Add skills, eye evolution, sparse field gems, and temporary pickups."""

    def new_run(self, start=True, mode="standard"):
        result = super().new_run(start=start, mode=mode)
        self.skill_evolutions = {}
        self.expansion_clock = {"arc": 2.4, "frost": 4.0, "meteor": 3.0,
                                "echo": 1.0, "eye": 1.2}
        self.arc_fx = []
        self.eye_fx = []
        self.hailstorm_volley = 0
        self.hailstorm_fx = 0.0
        self.meteor_mark = None
        self.error404_cd = 0.0
        self.error404_active = 0.0
        self.error404_resolve = False
        self.error404_timer = 70.0
        self.ambient_gem_cd = random.uniform(3.5, 5.0)
        self.ambient_pickup_cd = random.uniform(66.0, 88.0)
        self.world_pickups = []
        self.pickup_buffs = {}
        self.veil_timer = 0.0
        self.aegis_charges = 0
        self.aegis_fx = 0.0
        self.ward_cd = 0.0
        self.laststand_cd = 0.0
        self.siphon_cd = 0.0
        # Seed a small, visible field of XP crystals immediately; further
        # crystals replenish slowly around the player's changing route.
        for _ in range(8):
            self._spawn_field_gem()
        return result

    def begin_levelup(self):
        if getattr(self, "boss_reward_pending", False):
            return self.begin_boss_reward()
        return super().begin_levelup()

    def begin_boss_reward(self):
        """Offer one upgrade from every currently owned, non-maxed skill."""
        from .content import UP_BY_KEY
        self.choices = []
        for key, level in self.p.upg.items():
            definition = UP_BY_KEY.get(key)
            if not definition or level <= 0 or level >= definition["max"]:
                continue
            card = dict(definition)
            card.update(kind="skill", level_from=level, level_to=level + 1)
            self.choices.append(card)
        self.choices.sort(key=lambda card: (card["name"], card["key"]))
        self.sel = 0
        if not self.choices:
            self._complete_boss_reward()
            if self.pending > 0:
                super().begin_levelup()
            elif self.boss_reward_victory:
                self.boss_reward_victory = False
                self.win_sequence()
            else:
                self.set_state("play")
            return
        self.boss_reward_active = True
        self.set_state("boss_reward")
        self.audio.play("levelup")

    def _complete_boss_reward(self):
        self.boss_reward_pending = False
        self.boss_reward_active = False
        # Pull nearby crystals in after the reward, so the player gets a clear
        # moment to choose before the field sweeps back toward them.
        radius_sq = 250 ** 2
        for gem in self.gems:
            dx, dy = self.p.x - gem.x, self.p.y - gem.y
            if dx * dx + dy * dy <= radius_sq:
                gem.pull = max(gem.pull, 220.0)

    def _finish_boss_victory_if_ready(self):
        if self.boss_reward_victory and self.state == "play":
            self.boss_reward_victory = False
            self.win_sequence()

    def roll_choices(self):
        # Level 8 grants the eighth eye. Only the next Eye upgrade (level 9)
        # opens the three-form evolution choice.
        if (getattr(self, "p", None) and self.p.upg.get("eye", 0) >= 9
                and "eye" not in self.skill_evolutions):
            return self._eye_evolution_cards()
        return super().roll_choices()

    def _eye_evolution_cards(self):
        return [_skill_card(item["key"], item["name"], item["desc"], item["col"])
                for item in EYE_EVOLUTIONS.values()]

    def pick_upgrade(self):
        boss_reward = getattr(self, "boss_reward_active", False)
        card = self.choices[self.sel]
        if card.get("kind") == "evolution":
            evolution = EYE_EVOLUTIONS[card["key"]]["branch"]
            self.skill_evolutions["eye"] = evolution
            self.audio.play("eye_evolve")
            self.burst(self.p.x, self.p.y, EYE_EVOLUTIONS[card["key"]]["col"], 32, 100, 0.7)
            if self.pending > 0:
                self.begin_levelup()
            else:
                self.set_state("play")
            self._finish_boss_victory_if_ready()
            return
        old_eye = self.p.upg.get("eye", 0)
        if boss_reward:
            # Clear the director gate before the base picker asks for any
            # queued XP level-ups, otherwise it would reopen this reward.
            self.boss_reward_pending = False
            self.boss_reward_active = False
        super().pick_upgrade()
        if boss_reward:
            self._complete_boss_reward()
        if old_eye < 9 <= self.p.upg.get("eye", 0) and "eye" not in self.skill_evolutions:
            self.choices = self._eye_evolution_cards()
            self.sel = 0
            self.set_state("levelup")
        self._finish_boss_victory_if_ready()

    def draw_levelup(self, surf):
        """Same card layout, with a distinct evolution-choice treatment."""
        if getattr(self, "boss_reward_active", False):
            return self.draw_boss_reward(surf)
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "EVOLVE THE WATCHER!" if self.choices and
                  self.choices[0].get("kind") == "evolution" else "LEVEL UP!",
                  W // 2, 12, YELLOW, 3, "c")
        n = len(self.choices)
        cw, ch, gap = 92, 88, 8
        x0 = (W - (n * cw + (n - 1) * gap)) // 2
        for i, card in enumerate(self.choices):
            x, y = x0 + i * (cw + gap), 44 - (4 if i == self.sel else 0)
            selected = i == self.sel
            is_super = card.get("kind") == "super"
            is_evolution = card.get("kind") == "evolution"
            pygame.draw.rect(surf, BLACK, (x - 2, y - 2, cw + 4, ch + 4))
            pygame.draw.rect(surf, WHITE if selected else DGRAY, (x - 1, y - 1, cw + 2, ch + 2))
            pygame.draw.rect(surf, (36, 30, 62) if selected else (26, 22, 46), (x, y, cw, ch))
            frame = YELLOW if is_super else card["col"]
            pygame.draw.rect(surf, frame, (x, y, cw, 3))
            if is_super or is_evolution:
                pygame.draw.rect(surf, frame, (x - 2, y - 2, cw + 4, ch + 4), 2)
            draw_text(surf, "%d" % (i + 1), x + 4, y + 7, GRAY, 1)
            if is_super:
                draw_text(surf, "SUPER!", x + cw - 4, y + 7, YELLOW, 1, "r")
            elif is_evolution:
                draw_text(surf, "EVOLVE", x + cw - 4, y + 7, frame, 1, "r")
            ix = x + cw // 2 - 16
            pygame.draw.rect(surf, BLACK, (ix, y + 9, 32, 32))
            pygame.draw.rect(surf, frame, (ix + 1, y + 10, 30, 30))
            pygame.draw.rect(surf, (30, 26, 52), (ix + 2, y + 11, 28, 28))
            icon = self.art.icons2.get(card["key"])
            if icon:
                surf.blit(icon, (ix + 2, y + 11))
            draw_text(surf, card["name"], x + cw // 2, y + 44, WHITE, 1, "c")
            for j, line in enumerate(textwrap.wrap(card["desc"], 21)[:3]):
                draw_text(surf, line, x + cw // 2, y + 54 + j * 7, GRAY, 1, "c")
            if is_evolution:
                label = "CHOOSE FORM"
                color = frame
            else:
                level = self.p.upg.get(card["key"], 0)
                label = "NEW!" if level == 0 and card["key"] in ("blades", "nova") else "LV %d > %d" % (level, level + 1)
                color = YELLOW if level == 0 else CYAN
            draw_text(surf, label, x + cw // 2, y + ch - 9, color, 1, "c")
        pygame.draw.rect(surf, DGRAY, (W // 2 - 43, H - 20, 86, 13), 1)
        draw_text(surf, "REROLL %d+%d [R/TAP]" %
                  (getattr(self, "levelup_free_rerolls", 0), self.p.rerolls),
                  W // 2, H - 16, WHITE, 1, "c")

    def draw_boss_reward(self, surf):
        """A compact paged choice shows every owned skill, not random offers."""
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "SOUL SIGIL", W // 2, 10, CYAN, 3, "c")
        draw_text(surf, "CHOOSE ONE SKILL TO IMPROVE", W // 2, 31, WHITE, 1, "c")
        page_size = 3
        page = self.sel // page_size
        start = page * page_size
        visible = self.choices[start:start + page_size]
        cw, ch, gap = min(82, (W - 48) // 3), 72, 5
        total = len(visible) * cw + max(0, len(visible) - 1) * gap
        x0 = (W - total) // 2
        y = max(48, (H - ch) // 2 - 2)
        for local_i, card in enumerate(visible):
            i = start + local_i
            x = x0 + local_i * (cw + gap)
            selected = i == self.sel
            pygame.draw.rect(surf, WHITE if selected else DGRAY,
                             (x - 2, y - 2, cw + 4, ch + 4))
            pygame.draw.rect(surf, (36, 30, 62), (x, y, cw, ch))
            pygame.draw.rect(surf, card["col"], (x, y, cw, 3))
            icon = self.art.icons2.get(card["key"])
            if icon:
                surf.blit(icon, (x + cw // 2 - 12, y + 8))
            draw_text(surf, card["name"], x + cw // 2, y + 35, WHITE, 1, "c")
            draw_text(surf, "LV %d > %d" % (card["level_from"], card["level_to"]),
                      x + cw // 2, y + 49, YELLOW if selected else GRAY, 1, "c")
        pages = (len(self.choices) + page_size - 1) // page_size
        draw_text(surf, "SKILLS %d / %d" % (self.sel + 1, len(self.choices)),
                  W // 2, y + ch + 8, GRAY, 1, "c")
        if page > 0:
            draw_text(surf, "<", 10, y + ch // 2 - 3, WHITE, 2, "c")
        if page + 1 < pages:
            draw_text(surf, ">", W - 10, y + ch // 2 - 3, WHITE, 2, "c")
        draw_text(surf, "ARROWS / TAP   ENTER PICK", W // 2, H - 12, GRAY, 1, "c")

    def update_play(self, real_dt):
        self._advance_error404(real_dt)
        super().update_play(real_dt)
        if (self.state == "play" and not self.dying and self.end_timer is None and
                getattr(self, "boss_reward_pending", False)):
            self.begin_boss_reward()
        if self.state != "play":
            return
        dt = max(0.0, real_dt)
        self._update_expansion_skills(dt)
        self._update_ambient_drops(dt)
        self._update_pickups(dt)

    def _advance_error404(self, dt):
        if self.error404_active > 0:
            self.error404_active = max(0.0, self.error404_active - dt)
            self.freeze = max(self.freeze, 0.1)
            if self.error404_active == 0 and not self.error404_resolve:
                self.error404_resolve = True
                for enemy in list(self.enemies):
                    if enemy.dead:
                        continue
                    if enemy.kind == "boss":
                        self.hurt_enemy(enemy, enemy.maxhp * 0.10, 0, 0)
                        enemy.flash = 0.35
                    else:
                        self.kill_enemy(enemy)
                self.error404_cd = self.error404_timer
                self.error404_resolve = False
                self.freeze = 0.0
            return
        if self.p and self.p.upg.get("error404", 0):
            self.error404_cd = max(0.0, self.error404_cd - dt)
            if self.error404_cd <= 0 and sum(not e.dead for e in self.enemies) >= 6:
                self.error404_active = 0.72
                self.error404_cd = self.error404_timer
                self.audio.play("error404")
                self.trauma = min(1.0, self.trauma + 0.18)

    def _update_expansion_skills(self, dt):
        p = self.p
        upg = p.upg
        for key in ("arc", "frost", "meteor", "echo", "eye"):
            level = upg.get(key, 0)
            if not level:
                continue
            self.expansion_clock[key] -= dt
            if self.expansion_clock[key] <= 0:
                getattr(self, "_cast_" + key)(level)

        for fx in self.arc_fx:
            fx["t"] -= dt
        self.arc_fx = [fx for fx in self.arc_fx if fx["t"] > 0]
        self._advance_eye_fx(dt)
        self.hailstorm_fx = max(0.0, self.hailstorm_fx - dt)
        if self.meteor_mark:
            self.meteor_mark["t"] -= dt
            if self.meteor_mark["t"] <= 0:
                self._detonate_meteor()

        self.veil_timer = max(0.0, self.veil_timer - dt)
        self.aegis_fx = max(0.0, self.aegis_fx - dt)
        self.ward_cd = max(0.0, self.ward_cd - dt)
        self.laststand_cd = max(0.0, self.laststand_cd - dt)
        self.siphon_cd = max(0.0, self.siphon_cd - dt)
        if upg.get("ward", 0) and self.aegis_charges == 0 and self.ward_cd <= 0:
            self.aegis_charges = 1
            self.ward_cd = max(9.0, 27.0 - upg["ward"] * 3.0)

        for name, (stat, factor, _duration) in BUFFS.items():
            timer = self.pickup_buffs.get(name)
            if timer is None:
                continue
            timer -= dt
            if timer <= 0:
                setattr(p, stat, getattr(p, stat) / factor)
                del self.pickup_buffs[name]
            else:
                self.pickup_buffs[name] = timer

    def _cast_arc(self, level):
        self.expansion_clock["arc"] = max(1.25, 4.2 - level * 0.42)
        target = self.nearest_enemy(175)
        if not target:
            return
        chain = [target]
        previous = target
        for _ in range(1 + level):
            candidates = [e for e in self.enemies if not e.dead and e not in chain
                          and (e.x - previous.x) ** 2 + (e.y - previous.y) ** 2 < 82 ** 2]
            if not candidates:
                break
            previous = min(candidates, key=lambda e: (e.x - previous.x) ** 2 + (e.y - previous.y) ** 2)
            chain.append(previous)
        points = [(self.p.x, self.p.y)]
        for enemy in chain:
            points.append((enemy.x, enemy.y))
            self.hurt_enemy(enemy, (8 + 3 * level) * self.p.dmg_mult, 0, 0)
        self.arc_fx.append({"points": points, "t": 0.18})
        self.audio.play("arc_spark")

    def _cast_frost(self, level):
        self.expansion_clock["frost"] = max(3.2, 8.0 - level * 0.85)
        radius = 36 + level * 8
        self.nova_ring = [0.0, radius, -1]
        self.audio.play("frost_nova")
        for enemy in self.enemies:
            if enemy.dead:
                continue
            dx, dy = enemy.x - self.p.x, enemy.y - self.p.y
            distance = math.hypot(dx, dy)
            if distance <= radius:
                self.hurt_enemy(enemy, (7 + 3 * level) * self.p.dmg_mult,
                                dx / (distance or 1) * 45, dy / (distance or 1) * 45)
        self.freeze = max(self.freeze, 0.07)

    def _cast_meteor(self, level):
        self.expansion_clock["meteor"] = max(3.8, 9.5 - level * 0.9)
        target = self.nearest_enemy(220)
        if not target:
            return
        self.meteor_mark = {"x": target.x, "y": target.y, "level": level, "t": 0.58}
        self.audio.play("meteor_mark")

    def _detonate_meteor(self):
        mark, self.meteor_mark = self.meteor_mark, None
        radius = 26 + mark["level"] * 5
        for enemy in self.enemies:
            if not enemy.dead and (enemy.x - mark["x"]) ** 2 + (enemy.y - mark["y"]) ** 2 < radius ** 2:
                dx, dy = enemy.x - mark["x"], enemy.y - mark["y"]
                distance = math.hypot(dx, dy) or 1
                self.hurt_enemy(enemy, (26 + 12 * mark["level"]) * self.p.dmg_mult,
                                dx / distance * 90, dy / distance * 90)
        self.burst(mark["x"], mark["y"], (255, 144, 58), 22, 100, 0.55, 2)
        self.audio.play("meteor")

    def _cast_echo(self, level):
        self.expansion_clock["echo"] = 0.45
        chance = min(0.8, 0.16 + level * 0.11)
        if random.random() > chance:
            return
        target = self.nearest_enemy(220)
        if not target:
            return
        angle = math.atan2(target.y - self.p.y, target.x - self.p.x)
        self.bolts.append(Bolt(self.p.x, self.p.y, math.cos(angle) * 235,
                               math.sin(angle) * 235, self.p.bolt_dmg * self.p.dmg_mult * 0.7,
                               self.p.pierce, False))
        self.audio.play("echo_shot")

    def _cast_eye(self, level):
        branch = self.skill_evolutions.get("eye")
        # Keep attack origins identical to the visible eye positions drawn
        # above the wizard. A shot from each eye should never start at the
        # wizard's body centre.
        eye_positions = self._watcher_eye_positions(1 if branch else min(level, 8))
        if not branch:
            self.expansion_clock["eye"] = max(0.38, 1.08 - level * 0.085)
            targets = sorted((enemy for enemy in self.enemies if not enemy.dead),
                             key=lambda enemy: (enemy.x - self.p.x) ** 2 + (enemy.y - self.p.y) ** 2)
            targets = [enemy for enemy in targets
                       if (enemy.x - self.p.x) ** 2 + (enemy.y - self.p.y) ** 2 <= 270 ** 2]
            if targets:
                shot_count = len(eye_positions)
                for i in range(shot_count):
                    target = targets[i % len(targets)]
                    origin_x, origin_y = eye_positions[i]
                    angle = math.atan2(target.y - origin_y, target.x - origin_x)
                    vx, vy = math.cos(angle) * 340, math.sin(angle) * 340
                    damage = (9 + level * 1.4) * self.p.dmg_mult
                    self.eye_fx.append({"kind": "shot", "x": origin_x, "y": origin_y,
                                        "vx": vx, "vy": vy, "angle": angle,
                                        "dmg": damage, "t": 0.62})
                self.audio.play("eye_shot")
            return
        if branch == "red":
            self.expansion_clock["eye"] = 4.6
            target = self.nearest_enemy(240)
            if target:
                origin_x, origin_y = eye_positions[0]
                dx, dy = target.x - origin_x, target.y - origin_y
                length = math.hypot(dx, dy) or 1
                ux, uy = dx / length, dy / length
                end = (origin_x + ux * 260, origin_y + uy * 260)
                self.eye_fx.append({"kind": "laser", "a": (origin_x, origin_y), "b": end, "t": 0.2})
                for enemy in self.enemies:
                    if enemy.dead:
                        continue
                    ex, ey = enemy.x - origin_x, enemy.y - origin_y
                    along = ex * ux + ey * uy
                    side = abs(ex * uy - ey * ux)
                    if 0 <= along <= 260 and side < enemy.r + 5:
                        self.hurt_enemy(enemy, 72 * self.p.dmg_mult, ux * 80, uy * 80)
                self.audio.play("eye_laser")
        elif branch == "purple":
            self.expansion_clock["eye"] = 0.82
            # Every evolved eye cuts its own target lane. Each lane is a short
            # fan of repeated crescents, and the swept ray can hit a crowd
            # instead of stopping at the first enemy.
            for eye_index, (origin_x, origin_y) in enumerate(eye_positions):
                target = min((enemy for enemy in self.enemies if not enemy.dead and
                              (enemy.x - origin_x) ** 2 + (enemy.y - origin_y) ** 2 <= 185 ** 2),
                             key=lambda enemy: (enemy.x - origin_x) ** 2 +
                             (enemy.y - origin_y) ** 2, default=None)
                if target is None:
                    continue
                base_angle = math.atan2(target.y - origin_y, target.x - origin_x)
                for cut in range(4):
                    angle = base_angle + (cut - 1.5) * 0.10
                    self.eye_fx.append({"kind": "slash", "origin": (origin_x, origin_y),
                                        "angle": angle, "t": 0.22 + cut * 0.025,
                                        "life": 0.22 + cut * 0.025,
                                        "reach": 150, "wide": 20, "eye": eye_index})
                    ux, uy = math.cos(angle), math.sin(angle)
                    hit_count = 0
                    for enemy in self.enemies:
                        if enemy.dead:
                            continue
                        dx, dy = enemy.x - origin_x, enemy.y - origin_y
                        along = dx * ux + dy * uy
                        across = abs(dx * uy - dy * ux)
                        if 0 <= along <= 150 and across <= 20 + enemy.r:
                            if len(self.eye_fx) < 90:
                                self.eye_fx.append({"kind": "cut", "origin": (enemy.x, enemy.y),
                                                    "angle": angle + math.pi / 2,
                                                    "t": 0.20, "life": 0.20})
                            self.hurt_enemy(enemy, 42 * self.p.dmg_mult,
                                            ux * 110, uy * 110)
                            hit_count += 1
                            if hit_count >= 6:
                                break
            self.audio.play("eye_slash")
        else:
            self.expansion_clock["eye"] = 3.8
            origin_x, origin_y = eye_positions[0]
            radius = 84
            self.eye_fx.append({"kind": "pulse", "origin": (origin_x, origin_y), "t": 0.34})
            for enemy in self.enemies:
                dx, dy = enemy.x - origin_x, enemy.y - origin_y
                distance = math.hypot(dx, dy) or 1
                if not enemy.dead and distance < radius:
                    self.hurt_enemy(enemy, 38 * self.p.dmg_mult,
                                    dx / distance * 150, dy / distance * 150)
            self.audio.play("eye_pulse")

    def _watcher_eye_positions(self, count):
        """Return the world-space centers used for both eyes and their shots."""
        count = max(1, min(8, int(count)))
        if count == 1:
            return [(self.p.x, self.p.y - 17)]
        positions = []
        for index in range(count):
            angle = math.pi + math.pi * index / (count - 1)
            positions.append((self.p.x + math.cos(angle) * 17,
                              self.p.y + math.sin(angle) * 15 - 2))
        return positions

    def _hailstorm_volley(self):
        """Every fourth normal volley, release a visible 16-bolt ring."""
        if not self.p.upg.get("hailstorm", 0):
            return
        self.hailstorm_volley = (self.hailstorm_volley + 1) % 4
        if self.hailstorm_volley:
            return
        damage = self.p.bolt_dmg * self.p.dmg_mult * 0.7
        for index in range(16):
            angle = index * math.tau / 16
            self.bolts.append(Bolt(self.p.x, self.p.y, math.cos(angle) * 220,
                                   math.sin(angle) * 220, damage, 0, False))
        self.hailstorm_fx = 0.24
        self.audio.play("nova")

    def _advance_eye_fx(self, dt):
        """Move Eye shots with swept collision so fast bolts cannot skip targets."""
        remaining = []
        for fx in self.eye_fx:
            fx["t"] -= dt
            if fx.get("kind") == "shot":
                old_x, old_y = fx["x"], fx["y"]
                new_x = old_x + fx["vx"] * dt
                new_y = old_y + fx["vy"] * dt
                dx, dy = new_x - old_x, new_y - old_y
                length_sq = dx * dx + dy * dy or 1.0
                for enemy in self.enemies:
                    if enemy.dead:
                        continue
                    rel_x, rel_y = enemy.x - old_x, enemy.y - old_y
                    along = max(0.0, min(1.0, (rel_x * dx + rel_y * dy) / length_sq))
                    near_x, near_y = old_x + along * dx, old_y + along * dy
                    radius = enemy.r + 4
                    if (enemy.x - near_x) ** 2 + (enemy.y - near_y) ** 2 <= radius * radius:
                        speed = math.hypot(fx["vx"], fx["vy"]) or 1.0
                        self.hurt_enemy(enemy, fx["dmg"], fx["vx"] / speed * 90,
                                        fx["vy"] / speed * 90)
                        fx["t"] = 0.0
                        break
                fx["x"], fx["y"] = new_x, new_y
            if fx["t"] > 0:
                remaining.append(fx)
        self.eye_fx = remaining

    def _update_ambient_drops(self, dt):
        self.ambient_gem_cd -= dt
        if self.ambient_gem_cd <= 0:
            self.ambient_gem_cd = random.uniform(3.5, 5.5)
            # Keep a sparse rolling supply near the player's current route.
            # Gems left far behind must not prevent replenishment here.
            local_radius = max(W, H) * 0.9
            local_radius_sq = local_radius * local_radius
            local_gems = sum(g.kind == "field_xp" and
                             (g.x - self.p.x) ** 2 + (g.y - self.p.y) ** 2 < local_radius_sq
                             for g in self.gems)
            # Seed a handful at the start, then keep replenishing as the
            # player explores rather than counting crystals left at spawn.
            if local_gems < 9:
                self._spawn_field_gem()

        self.ambient_pickup_cd -= dt
        if self.ambient_pickup_cd <= 0:
            self.ambient_pickup_cd = random.uniform(88.0, 118.0)
            if len(self.world_pickups) < 2:
                kind = random.choice(tuple(PICKUP_COLORS))
                angle = random.uniform(0, math.tau)
                radius = random.uniform(100, 165)
                self.world_pickups.append({"kind": kind,
                    "x": self.p.x + math.cos(angle) * radius,
                    "y": self.p.y + math.sin(angle) * radius,
                    "life": 42.0, "phase": random.random() * math.tau})

    def _spawn_field_gem(self):
        # Spawn just outside the camera rectangle so gems never pop into view.
        # Their positions are world-space, so they enter naturally as the
        # player explores in any direction.
        angle = random.uniform(0, math.tau)
        dx, dy = math.cos(angle), math.sin(angle)
        half_w, half_h = W * 0.5, H * 0.5
        exit_x = half_w / abs(dx) if abs(dx) > 1e-6 else float("inf")
        exit_y = half_h / abs(dy) if abs(dy) > 1e-6 else float("inf")
        radius = min(exit_x, exit_y) + random.uniform(10.0, 30.0)
        x = self.p.x + dx * radius
        y = self.p.y + dy * radius
        self.gems.append(Gem(x, y, 1, "field_xp"))

    def _update_pickups(self, dt):
        remain = []
        for item in self.world_pickups:
            item["life"] -= dt
            item["phase"] += dt
            dx, dy = self.p.x - item["x"], self.p.y - item["y"]
            if dx * dx + dy * dy < 12 ** 2:
                self._collect_pickup(item["kind"])
                self.burst(item["x"], item["y"], PICKUP_COLORS[item["kind"]], 14, 70, 0.45)
                self.audio.play("pickup_" + item["kind"])
            elif item["life"] > 0:
                remain.append(item)
        self.world_pickups = remain

    def _collect_pickup(self, kind):
        p = self.p
        if kind == "veil":
            self.veil_timer = 5.5
            p.iframes = max(p.iframes, 5.5)
        elif kind == "aegis":
            self.aegis_charges = 1
            self.aegis_fx = 5.0
        elif kind == "mend":
            p.hp = min(p.maxhp, p.hp + p.maxhp * 0.35)
            self.float_text(p.x, p.y - 12, "MEND", PICKUP_COLORS[kind])
        else:
            stat, factor, duration = BUFFS[kind]
            if kind not in self.pickup_buffs:
                setattr(p, stat, getattr(p, stat) * factor)
            self.pickup_buffs[kind] = duration

    def hurt_player(self, dmg, ux=0.0, uy=0.0):
        p = self.p
        if p.iframes > 0 or self.dying:
            return
        if self.aegis_charges:
            self.aegis_charges = 0
            self.aegis_fx = 0.45
            p.iframes = 0.35
            self.audio.play("aegis")
            self.burst(p.x, p.y, PICKUP_COLORS["aegis"], 18, 80, 0.45)
            return
        if (p.upg.get("laststand", 0) and self.laststand_cd <= 0
                and p.hp - dmg <= p.maxhp * 0.22):
            level = p.upg["laststand"]
            p.hp = max(p.hp, p.maxhp * (0.18 + level * 0.035))
            p.iframes = 1.0 + level * 0.2
            self.laststand_cd = max(32.0, 70.0 - level * 7.0)
            self.audio.play("last_stand")
            self.burst(p.x, p.y, (255, 90, 100), 18 + level * 2, 85, 0.55)
            return
        super().hurt_player(dmg, ux, uy)

    def kill_enemy(self, enemy):
        already_dead = enemy.dead
        super().kill_enemy(enemy)
        if not already_dead and self.p.upg.get("siphon", 0) and self.siphon_cd <= 0:
            level = self.p.upg["siphon"]
            self.p.hp = min(self.p.maxhp, self.p.hp + 0.35 * level)
            self.siphon_cd = 0.65

    def draw_expansion_world(self, surf):
        if not self.p:
            return
        cx, cy = int(self.p.x - W / 2), int(self.p.y - H / 2)
        # Eyes stay anchored to the player instead of circling around them.
        eye_level = self.p.upg.get("eye", 0)
        if eye_level:
            branch = self.skill_evolutions.get("eye")
            eye_count = 1 if branch else min(8, eye_level)
            branch_color = {"red": (255, 72, 72), "purple": (195, 100, 255),
                            "amber": (255, 195, 62)}.get(branch, (190, 120, 255))
            eye_size = 3 if branch else 2
            for world_x, world_y in self._watcher_eye_positions(eye_count):
                ex, ey = int(world_x - cx), int(world_y - cy)
                # A compact pixel eye (not a floating orb): dark outline,
                # narrow colored shell, and a bright pupil/highlight.
                pygame.draw.polygon(surf, BLACK, ((ex - eye_size - 1, ey),
                                                  (ex - 1, ey - eye_size),
                                                  (ex + 1, ey - eye_size),
                                                  (ex + eye_size + 1, ey),
                                                  (ex + 1, ey + eye_size),
                                                  (ex - 1, ey + eye_size)))
                pygame.draw.polygon(surf, branch_color, ((ex - eye_size, ey),
                                                         (ex - 1, ey - eye_size + 1),
                                                         (ex + 1, ey - eye_size + 1),
                                                         (ex + eye_size, ey),
                                                         (ex + 1, ey + eye_size - 1),
                                                         (ex - 1, ey + eye_size - 1)))
                pygame.draw.rect(surf, WHITE, (ex - 1, ey - 1, 3, 2))
                surf.set_at((ex, ey), branch_color)
        # Floating, individually shaped temporary pickups.
        for item in self.world_pickups:
            x = int(item["x"] - cx)
            y = int(item["y"] - cy + math.sin(item["phase"] * 2.8) * 2)
            col = PICKUP_COLORS[item["kind"]]
            pygame.draw.circle(surf, (18, 16, 32), (x, y), 6)
            pygame.draw.circle(surf, col, (x, y), 5, 1)
            kind = item["kind"]
            if kind == "veil":
                pygame.draw.arc(surf, col, (x - 3, y - 3, 6, 6), 0.35, 5.9, 1)
                pygame.draw.circle(surf, WHITE, (x + 1, y - 1), 1)
            elif kind == "aegis":
                pygame.draw.polygon(surf, col, ((x, y - 4), (x + 3, y - 2), (x + 3, y + 2), (x, y + 4), (x - 3, y + 2), (x - 3, y - 2)), 1)
                pygame.draw.line(surf, WHITE, (x - 1, y), (x + 1, y), 1)
            elif kind == "haste":
                pygame.draw.polygon(surf, col, ((x + 3, y - 4), (x, y), (x + 2, y), (x - 3, y + 4), (x - 1, y), (x - 2, y)))
            elif kind == "frenzy":
                pygame.draw.polygon(surf, col, ((x, y - 4), (x + 3, y - 1), (x + 2, y + 3), (x - 2, y + 3), (x - 3, y - 1)))
                pygame.draw.circle(surf, WHITE, (x, y), 1)
            elif kind == "magnet":
                pygame.draw.arc(surf, col, (x - 3, y - 3, 6, 6), 0.1, 3.05, 1)
                pygame.draw.line(surf, WHITE, (x - 2, y + 2), (x - 2, y + 3), 1)
                pygame.draw.line(surf, WHITE, (x + 2, y + 2), (x + 2, y + 3), 1)
            else:
                pygame.draw.rect(surf, col, (x - 1, y - 3, 3, 6))
                pygame.draw.rect(surf, col, (x - 3, y - 1, 6, 3))
        # ERROR 404 freezes the world, then erases the ordinary swarm.
        if self.error404_active > 0:
            progress = 1.0 - self.error404_active / 0.72
            for y in range(0, H, 6):
                if (y // 6 + int(self.anim * 45)) % 2 == 0:
                    pygame.draw.line(surf, (70, 255, 220), (0, y), (W, y), 1)
            if int(self.anim * 18) % 2 == 0:
                pygame.draw.rect(surf, (20, 95, 85), (0, 0, W, H), 2)
            draw_text(surf, "ERROR 404", W // 2, H // 2 - 8, (110, 255, 230), 3, "c")
            draw_text(surf, "CRYPT ENEMIES NOT FOUND", W // 2, H // 2 + 9, WHITE, 1, "c")
        # Arc lightning and eye evolution attack silhouettes.
        for fx in self.arc_fx:
            pts = [(int(x - cx), int(y - cy)) for x, y in fx["points"]]
            if len(pts) > 1:
                pygame.draw.lines(surf, (25, 65, 125), False, pts, 3)
                pygame.draw.lines(surf, CYAN, False, pts, 1)
        for fx in self.eye_fx:
            if fx["kind"] == "shot":
                x, y = int(fx["x"] - cx), int(fx["y"] - cy)
                angle = fx.get("angle", 0.0)
                tip = (int(x + math.cos(angle) * 5), int(y + math.sin(angle) * 5))
                back = (int(x - math.cos(angle) * 3), int(y - math.sin(angle) * 3))
                perp = (-math.sin(angle) * 3, math.cos(angle) * 3)
                left = (int(x + perp[0]), int(y + perp[1]))
                right = (int(x - perp[0]), int(y - perp[1]))
                pygame.draw.polygon(surf, (72, 24, 132), (tip, left, back, right))
                pygame.draw.line(surf, (235, 190, 255), tip, back, 1)
                pygame.draw.circle(surf, WHITE, (int(x + math.cos(angle) * 2),
                                                 int(y + math.sin(angle) * 2)), 1)
            elif fx["kind"] == "laser":
                a = (int(fx["a"][0] - cx), int(fx["a"][1] - cy))
                b = (int(fx["b"][0] - cx), int(fx["b"][1] - cy))
                pygame.draw.line(surf, (100, 8, 18), a, b, 5)
                pygame.draw.line(surf, (255, 82, 82), a, b, 2)
                pygame.draw.line(surf, WHITE, a, b, 1)
            elif fx["kind"] == "slash":
                angle = fx["angle"]
                origin_x, origin_y = fx.get("origin", (self.p.x, self.p.y))
                progress = 1.0 - fx["t"] / max(0.001, fx.get("life", 0.16))
                reach = fx.get("reach", 42) + int(progress * (fx.get("reach", 72) * 0.3))
                mid_x = int(origin_x - cx + math.cos(angle) * reach)
                mid_y = int(origin_y - cy + math.sin(angle) * reach)
                perp_x, perp_y = -math.sin(angle), math.cos(angle)
                half_width = fx.get("wide", 25)
                start = (int(mid_x - perp_x * half_width), int(mid_y - perp_y * half_width))
                end = (int(mid_x + perp_x * half_width), int(mid_y + perp_y * half_width))
                pygame.draw.line(surf, (72, 28, 120), start, end, 5)
                pygame.draw.line(surf, (190, 92, 255), start, end, 3)
                pygame.draw.line(surf, (250, 228, 255), start, end, 1)
            elif fx["kind"] == "cut":
                # Each struck monster gets a separate crossed, tapered cut
                # mark, so the effect reads as impacts rather than a lone beam.
                progress = 1.0 - fx["t"] / max(0.001, fx.get("life", 0.20))
                ox, oy = fx["origin"]
                x, y = int(ox - cx), int(oy - cy)
                angle = fx["angle"] + progress * 0.30
                half = max(2, int(3 + progress * 5))
                for offset in (-2, 1):
                    a = angle + offset * 0.17
                    dx, dy = math.cos(a) * half, math.sin(a) * half
                    start = (int(x - dx), int(y - dy))
                    end = (int(x + dx), int(y + dy))
                    pygame.draw.line(surf, (112, 42, 176), start, end, 3)
                    pygame.draw.line(surf, (236, 207, 255), start, end, 1)
            else:
                radius = int(84 * (1.0 - fx["t"] / 0.34))
                origin_x, origin_y = fx.get("origin", (self.p.x, self.p.y))
                pygame.draw.circle(surf, (255, 195, 70),
                                   (int(origin_x - cx), int(origin_y - cy)), radius, 2)
        if self.aegis_fx > 0 and self.aegis_charges:
            pygame.draw.circle(surf, (110, 205, 255), (int(self.p.x - cx), int(self.p.y - cy)), 15, 1)
        if self.hailstorm_fx > 0:
            px, py = int(self.p.x - cx), int(self.p.y - cy)
            for index in range(16):
                angle = index * math.tau / 16
                a = (int(px + math.cos(angle) * 10), int(py + math.sin(angle) * 10))
                b = (int(px + math.cos(angle) * 20), int(py + math.sin(angle) * 20))
                pygame.draw.line(surf, (170, 230, 255), a, b, 2)

    def draw_expansion_hud(self, surf, x, y):
        if not self.p.upg.get("error404", 0):
            return x
        r = pygame.Rect(x, y, 18, 18)
        pygame.draw.rect(surf, (12, 24, 38), r)
        pygame.draw.rect(surf, (70, 240, 220), r, 1)
        # Custom 404 sigil; deliberately no level number, only cooldown/readiness.
        pygame.draw.line(surf, (70, 240, 220), (x + 4, y + 3), (x + 13, y + 3), 2)
        pygame.draw.line(surf, (70, 240, 220), (x + 4, y + 3), (x + 9, y + 8), 2)
        pygame.draw.line(surf, (70, 240, 220), (x + 9, y + 8), (x + 9, y + 13), 2)
        label = "RDY" if self.error404_cd <= 0 else str(int(math.ceil(self.error404_cd)))
        draw_text(surf, label, x + 9, y + 10, WHITE if label == "RDY" else CYAN, 1, "c")
        return x + 21

    def draw_expansion_player(self, surf, x, y):
        # The Veil actually hides the character silhouette; its outline remains
        # as a soft, deliberately non-solid shimmer so players retain spatial cues.
        if self.veil_timer > 0:
            pygame.draw.circle(surf, (130, 110, 240), (x, y), 8, 1)
            pygame.draw.circle(surf, (100, 220, 255), (x, y), 11, 1)
            return True
        return False

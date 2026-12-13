from ...shared import *
from ...entities import *
from .content import (
    HEAL_CARD,
    SKILLS,
    SUPER_CARDS,
    UPGRADES,
    UP_BY_KEY,
    SUPERS,
    almost_ready,
    apply_skill_level,
    describe,
    ready_supers,
)

GROUP_CLEAR_SKILLS = ("multi", "pierce", "blades", "nova")


def _save_unlocked(save, skill_id):
    if SKILLS.get(skill_id, {}).get("unlock", "default") == "default":
        return True
    if save is None:
        return True
    is_unlocked = getattr(save, "is_unlocked", None)
    if callable(is_unlocked):
        return bool(is_unlocked("skills", skill_id))
    if isinstance(save, dict):
        unlocked = save.get("unlocked", {})
        if isinstance(unlocked, dict) and "skills" in unlocked:
            return skill_id in unlocked["skills"]
    return True


def _call_save(save, method_name, *args):
    method = getattr(save, method_name, None)
    if callable(method):
        method(*args)


def _offer_for_card(card):
    if card["key"] == "heal":
        return {
            "id": "heal",
            "kind": "heal",
            "level_from": 0,
            "level_to": 1,
        }
    return {
        "id": card["key"],
        "kind": card.get("kind", "skill"),
        "level_from": card.get("level_from", 0),
        "level_to": card.get("level_to", 1),
    }


def _card_for_offer(offer):
    if offer["kind"] == "heal":
        return HEAL_CARD
    if offer["kind"] == "super":
        return SUPER_CARDS[offer["id"]]
    card = dict(UP_BY_KEY[offer["id"]])
    card.update({
        "kind": "skill",
        "level_from": offer["level_from"],
        "level_to": offer["level_to"],
    })
    return card


def roll_offers(player, save=None, rng=random, n=3, force_weapon=False,
                force_group_weapon=False):
    """Build level-up offers without changing the legacy card interface."""
    ready = ready_supers(player)
    available = [
        skill
        for skill in UPGRADES
        if player.upg.get(skill["key"], 0) < skill["max"]
        and not any(player.upg.get(super_id, 0) > 0 and
                    skill["key"] in super_skill.get("replaces", ())
                    for super_id, super_skill in SUPERS.items())
        and _save_unlocked(save, skill["key"])
    ]

    selected = []
    if ready:
        selected.append({
            "id": ready[0],
            "kind": "super",
            "level_from": 0,
            "level_to": 1,
        })

    remaining = list(available)
    if force_group_weapon:
        group_weapons = [skill for skill in remaining
                         if skill["key"] in GROUP_CLEAR_SKILLS]
        if group_weapons:
            weapon = rng.choice(group_weapons)
            selected.append({
                "id": weapon["key"],
                "kind": "skill",
                "level_from": player.upg.get(weapon["key"], 0),
                "level_to": player.upg.get(weapon["key"], 0) + 1,
            })
            remaining.remove(weapon)
    if force_weapon and not any(
            offer["kind"] == "skill" and SKILLS[offer["id"]]["kind"] == "weapon"
            for offer in selected):
        weapons = [
            skill for skill in remaining
            if SKILLS[skill["key"]]["kind"] == "weapon"
        ]
        if weapons:
            weapon = rng.choice(weapons)
            selected.append({
                "id": weapon["key"],
                "kind": "skill",
                "level_from": player.upg.get(weapon["key"], 0),
                "level_to": player.upg.get(weapon["key"], 0) + 1,
            })
            remaining.remove(weapon)

    while len(selected) < n and remaining:
        skill = rng.choice(remaining)
        remaining.remove(skill)
        level = player.upg.get(skill["key"], 0)
        selected.append({
            "id": skill["key"],
            "kind": "skill",
            "level_from": level,
            "level_to": level + 1,
        })

    while len(selected) < n:
        selected.append({
            "id": "heal",
            "kind": "heal",
            "level_from": 0,
            "level_to": 1,
        })

    return selected[:n]


def apply_offer(game, offer):
    """Apply a validated offer while keeping the current integration surface."""
    player = game.p
    offer_id = offer["id"]
    kind = offer["kind"]

    if kind == "heal":
        player.hp = min(player.maxhp, player.hp + player.maxhp * 0.4)
        return

    if kind == "super":
        if not ready_supers(player) or offer_id not in ready_supers(player):
            raise ValueError("Super skill is not ready: " + offer_id)
        if player.upg.get(offer_id, 0) > 0:
            raise ValueError("Super skill is already owned: " + offer_id)
        # Evolutions consume their listed ingredients. Reverse the exact
        # additive/multiplicative stat changes before removing their badges.
        for skill_id in SUPERS[offer_id].get("replaces", ()):
            level = player.upg.get(skill_id, 0)
            skill = SKILLS.get(skill_id)
            if not skill or not level:
                continue
            for effects in reversed(skill["levels"][:level]):
                for effect in reversed(effects):
                    stat, op, value = effect["stat"], effect["op"], effect["value"]
                    current = getattr(player, stat)
                    if op == "add":
                        setattr(player, stat, current - value)
                    elif op == "mul" and value:
                        setattr(player, stat, current / value)
                    else:
                        raise ValueError("Cannot consume non-reversible skill: " + skill_id)
            player.upg[skill_id] = 0
        player.upg[offer_id] = 1
        _call_save(game.save, "discover_super", offer_id)
        return

    if kind != "skill" or offer_id not in SKILLS:
        raise ValueError("Unsupported offer: " + offer_id)

    level = player.upg.get(offer_id, 0)
    if level != offer["level_from"]:
        raise ValueError("Offer level is stale: " + offer_id)
    apply_skill_level(player, offer_id)
    player.upg[offer_id] = level + 1
    _call_save(game.save, "mark_skill_seen", offer_id)
    if player.upg[offer_id] >= SKILLS[offer_id]["max_level"]:
        _call_save(game.save, "mark_skill_maxed", offer_id)


class SkillsMixin:
    def roll_choices(self):
        offers = roll_offers(
            self.p,
            self.save,
            random,
            3,
            force_weapon=getattr(self, "_weapon_pity_streak", 0) >= 3,
            force_group_weapon=(self.p.level <= 4 and not any(
                self.p.upg.get(skill_id, 0) > 0
                for skill_id in GROUP_CLEAR_SKILLS
            )),
        )
        return [_card_for_offer(offer) for offer in offers]

    def begin_levelup(self):
        self.pending -= 1
        # Each XP level-up gets one visible free reroll. Meta rerolls remain
        # an extra reserve rather than making the on-screen control inert at 0.
        self.levelup_free_rerolls = 1
        self.choices = self.roll_choices()
        self.sel = 0
        self.set_state("levelup")
        self.audio.play("levelup")

    def pick_upgrade(self):
        p = self.p
        card = self.choices[self.sel]
        offer = _offer_for_card(card)
        apply_offer(self, offer)
        if card["key"] == "nova":
            p.nova_t = min(p.nova_t, 1.0)
        if card.get("kind") == "super":
            self._weapon_pity_streak = 0
        elif card["key"] == "heal":
            self._weapon_pity_streak = getattr(self, "_weapon_pity_streak", 0) + 1
        elif SKILLS[card["key"]]["kind"] == "weapon":
            self._weapon_pity_streak = 0
        else:
            self._weapon_pity_streak = getattr(self, "_weapon_pity_streak", 0) + 1
        self.audio.play("confirm")
        self.burst(p.x, p.y, card["col"], 20, 80, 0.6)
        if self.pending > 0:
            self.begin_levelup()
        else:
            self.set_state("play")

    def nearest_enemy(self, rng):
        p, best, bd = self.p, None, rng * rng
        for e in self.enemies:
            d = (e.x - p.x) ** 2 + (e.y - p.y) ** 2
            if e.kind == "boss":
                d *= 0.2            # the Lich is always a priority target
            if d < bd and not e.dead:
                best, bd = e, d
        return best

    def update_play(self, real_dt):
        self.trauma = max(0.0, self.trauma - real_dt * 1.4)
        if self.flash_t > 0:
            self.flash_t -= real_dt
        if self.end_timer is not None:
            self.end_timer -= real_dt
            if self.end_timer <= 0:
                self.finish(self.won)
                return
        if self.freeze > 0:
            self.freeze -= real_dt
            return
        dt = real_dt * self.timescale
        p = self.p
        self.time += dt
        if self.banner:
            self.banner[1] -= real_dt
            if self.banner[1] <= 0:
                self.banner = None

        # --- player movement
        if not self.dying:
            mx, my = self.get_move()
            p.moving = bool(mx or my)
            if p.moving:
                n = math.hypot(mx, my)
                p.x += mx / n * p.speed * dt
                p.y += my / n * p.speed * dt
                p.walk += dt
                if mx:
                    p.face = 1 if mx > 0 else -1
            if p.iframes > 0:
                p.iframes -= dt
            if p.regen and p.hp < p.maxhp:
                p.hp = min(p.maxhp, p.hp + p.regen * dt)

            # --- auto fire
            p.fire_cd -= dt
            if p.fire_cd <= 0:
                tgt = self.nearest_enemy(165)
                if tgt:
                    p.fire_cd = p.interval
                    base = math.atan2(tgt.y - p.y, tgt.x - p.x)
                    for i in range(p.count):
                        a = base + (i - (p.count - 1) / 2.0) * 0.17
                        crit = random.random() < p.crit
                        dmg = p.bolt_dmg * p.dmg_mult * (2 if crit else 1)
                        self.bolts.append(Bolt(p.x, p.y, math.cos(a) * 235, math.sin(a) * 235, dmg, p.pierce, crit))
                    hailstorm = getattr(self, "_hailstorm_volley", None)
                    if callable(hailstorm):
                        hailstorm()
                    self.audio.play("shoot")
                else:
                    p.fire_cd = 0.05

            self.update_blades(dt)
            self.update_nova(dt)

        self.update_bolts(dt)
        self.update_enemies(dt)
        self.update_bullets(dt)
        self.director(dt)
        self.update_gems(dt)

        for pt in self.parts:
            pt[0] += pt[2] * dt
            pt[1] += pt[3] * dt
            pt[2] *= 1 - 3 * dt
            pt[3] *= 1 - 3 * dt
            pt[4] -= dt
        # Cap particles for performance
        if len(self.parts) > getattr(self, 'max_parts', 200):
            self.parts = self.parts[-getattr(self, 'max_parts', 200):]
        self.parts = [pt for pt in self.parts if pt[4] > 0]
        for tx in self.texts:
            tx[1] -= 22 * dt
            tx[4] -= dt
        # Cap floating texts
        if len(self.texts) > getattr(self, 'max_texts', 80):
            self.texts = self.texts[-getattr(self, 'max_texts', 80):]
        self.texts = [tx for tx in self.texts if tx[4] > 0]
        self.enemies = [e for e in self.enemies if not e.dead]

        if self.pending > 0 and not self.dying and self.end_timer is None:
            self.begin_levelup()

    def update_blades(self, dt):
        p = self.p
        if p.blades <= 0:
            return
        self.blade_angle += (3.2 + 0.3 * p.blades) * dt
        n = p.blades
        dmg = (7 + 1.5 * n) * p.dmg_mult
        for i in range(n):
            a = self.blade_angle + i * 6.2832 / n
            bx, by = p.x + math.cos(a) * 27, p.y + math.sin(a) * 27
            for e in self.enemies:
                if e.orb_cd <= 0 and (e.x - bx) ** 2 + (e.y - by) ** 2 < (e.r + 5) ** 2:
                    e.orb_cd = 0.3
                    self.hurt_enemy(e, dmg, math.cos(a) * 60, math.sin(a) * 60)

    def update_nova(self, dt):
        p = self.p
        if p.nova_lvl > 0:
            p.nova_t -= dt
            if p.nova_t <= 0:
                p.nova_t = max(2.2, 6.2 - 0.85 * p.nova_lvl)
                self.nova_id += 1
                self.nova_ring = [0.0, 48.0 + 14 * p.nova_lvl, self.nova_id]
                self.audio.play("nova")
                self.trauma = min(1.0, self.trauma + 0.25)
        ring = self.nova_ring
        if ring:
            ring[0] += ring[1] / 0.35 * dt
            if ring[2] >= 0:
                dmg = (14 + 7 * p.nova_lvl) * p.dmg_mult
                for e in self.enemies:
                    if e.nova == ring[2]:
                        continue
                    d = math.hypot(e.x - p.x, e.y - p.y)
                    if abs(d - ring[0]) < 14:
                        e.nova = ring[2]
                        self.hurt_enemy(e, dmg, (e.x - p.x) / (d or 1) * 230, (e.y - p.y) / (d or 1) * 230)
            if ring[0] > ring[1]:
                self.nova_ring = None

    def update_bolts(self, dt):
        for b in self.bolts:
            b.x += b.vx * dt
            b.y += b.vy * dt
            b.life -= dt
            for e in self.enemies:
                if e.dead or id(e) in b.hit:
                    continue
                rr = e.r + 3
                if (e.x - b.x) ** 2 + (e.y - b.y) ** 2 < rr * rr:
                    b.hit.add(id(e))
                    n = math.hypot(b.vx, b.vy)
                    self.hurt_enemy(e, b.dmg, b.vx / n * 90, b.vy / n * 90, b.crit)
                    self.burst(b.x, b.y, CYAN, 3, 50, 0.25)
                    if b.pierce <= 0:
                        b.life = 0
                        break
                    b.pierce -= 1
        self.bolts = [b for b in self.bolts if b.life > 0]

    def draw_levelup(self, surf):
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "LEVEL UP!", W // 2, 12, YELLOW, 3, "c")
        n = len(self.choices)
        cw, ch, gap = 92, 88, 8
        x0 = (W - (n * cw + (n - 1) * gap)) // 2
        for i, u in enumerate(self.choices):
            x, y = x0 + i * (cw + gap), 44 - (4 if i == self.sel else 0)
            sel = i == self.sel
            pygame.draw.rect(surf, BLACK, (x - 2, y - 2, cw + 4, ch + 4))
            pygame.draw.rect(surf, WHITE if sel else DGRAY, (x - 1, y - 1, cw + 2, ch + 2))
            pygame.draw.rect(surf, (36, 30, 62) if sel else (26, 22, 46), (x, y, cw, ch))
            is_super = u.get("kind") == "super"
            pygame.draw.rect(surf, YELLOW if is_super else u["col"], (x, y, cw, 3))
            if is_super:
                pygame.draw.rect(surf, YELLOW, (x - 2, y - 2, cw + 4, ch + 4), 2)
            draw_text(surf, "%d" % (i + 1), x + 4, y + 7, GRAY, 1)
            if is_super:
                draw_text(surf, "SUPER!", x + cw - 4, y + 7, YELLOW, 1, "r")
            # 28x28 icon in center
            ix = x + cw // 2 - 16
            pygame.draw.rect(surf, BLACK, (ix, y + 9, 32, 32))
            pygame.draw.rect(surf, u["col"], (ix + 1, y + 10, 30, 30))
            pygame.draw.rect(surf, (30, 26, 52), (ix + 2, y + 11, 28, 28))
            icon2 = self.art.icons2.get(u["key"])
            if icon2:
                surf.blit(icon2, (ix + 2, y + 11))
            draw_text(surf, u["name"], x + cw // 2, y + 44, WHITE, 1, "c")
            for j, line in enumerate(textwrap.wrap(u["desc"], 21)[:3]):
                draw_text(surf, line, x + cw // 2, y + 54 + j * 7, GRAY, 1, "c")
            lv = self.p.upg.get(u["key"], 0)
            if u["key"] != "heal":
                lab = "NEW!" if lv == 0 and u["key"] in ("blades", "nova") else "LV %d > %d" % (lv, lv + 1)
                draw_text(surf, lab, x + cw // 2, y + ch - 9, YELLOW if lv == 0 else CYAN, 1, "c")
        free_rerolls = getattr(self, "levelup_free_rerolls", 0)
        pygame.draw.rect(surf, DGRAY, (W // 2 - 43, H - 20, 86, 13), 1)
        draw_text(surf, "REROLL %d+%d [R/TAP]" %
                  (free_rerolls, self.p.rerolls), W // 2, H - 16, WHITE, 1, "c")

from ...shared import *
from ...entities import *
from .content import META
from ..role2_justin_skills.content import SKILLS, SUPERS


def _save_string_set(save, key, nested_key=None):
    if not isinstance(save, dict):
        return set()
    if nested_key:
        section = save.get(key, {})
        if not isinstance(section, dict):
            return set()
        values = section.get(nested_key, [])
    else:
        values = save.get(key, [])
    if not isinstance(values, list):
        return set()
    return {value for value in values if isinstance(value, str)}


def grimoire_entries(save, kind):
    """Return safe collection entries from Role 2 definitions."""
    kind = kind if kind in ("skills", "supers") else "skills"
    unlocked = _save_string_set(save, "unlocked", kind)
    collection = save.get("collection", {}) if isinstance(save, dict) else {}
    if not isinstance(collection, dict):
        collection = {}

    entries = []
    definitions = SKILLS if kind == "skills" else SUPERS
    if not isinstance(definitions, dict):
        return entries

    for item_id, definition in definitions.items():
        if not isinstance(item_id, str) or not isinstance(definition, dict):
            continue
        item_id = str(definition.get("id", item_id))
        if kind == "skills":
            seen = _save_string_set(collection, "skills_seen")
            maxed = _save_string_set(collection, "skills_maxed")
            if item_id in maxed:
                status = "MAXED"
            elif item_id in seen:
                status = "DISCOVERED"
            elif item_id in unlocked:
                status = "UNLOCKED"
            else:
                status = "LOCKED"
        else:
            discovered = _save_string_set(collection, "supers_discovered")
            if item_id in discovered or item_id in unlocked:
                status = "UNLOCKED"
            else:
                status = "LOCKED"

        safe_name = definition.get("name")
        if status == "LOCKED" or not isinstance(safe_name, str):
            safe_name = "???"
        safe_desc = definition.get("desc", []) if status != "LOCKED" else []
        if not isinstance(safe_desc, list):
            safe_desc = []
        safe_desc = [str(line) for line in safe_desc if isinstance(line, str)]

        entries.append({
            "id": item_id,
            "name": safe_name,
            "status": status,
            "kind": str(definition.get("kind", "super")) if kind == "skills" else "super",
            "tags": [str(tag) for tag in definition.get("tags", [])]
            if isinstance(definition.get("tags", []), list) else [],
            "desc": safe_desc,
            "max_level": definition.get("max_level", 1)
            if isinstance(definition.get("max_level", 1), int) else 1,
            "unlock": str(definition.get("unlock", "default")),
            "requires": definition.get("requires", {})
            if isinstance(definition.get("requires", {}), dict) else {},
            "min_player_level": definition.get("min_player_level", 1)
            if isinstance(definition.get("min_player_level", 1), int) else 1,
        })
    return entries


class MetaMixin:
    def buy_meta(self, i):
        key, _name, _desc, mx, cost = META[i]
        lvl = self.save["meta"].get(key, 0)
        if lvl >= mx:
            self.audio.play("deny")
            return
        price = cost(lvl)
        if self.save["gold"] < price:
            self.audio.play("deny")
            return
        self.save["gold"] -= price
        self.save["meta"][key] = lvl + 1
        write_save(self.save)
        self.audio.play("buy")

    def draw_title(self, surf):
        t = self.anim
        self.draw_floor(surf, int(t * 14), int(t * 7))
        for b in self.title_bats:
            b[0] = (b[0] + b[2] * self.real_dt) % (W + 40)
            y = b[1] + math.sin(t * 2 + b[3]) * 10
            img = self.art.frames["bat"][int(t * 10 + b[3]) % 2][0]
            surf.blit(img, (int(b[0]) - 20, int(y)))
        surf.blit(self.art.vignette, (0, 0))
        title = "CRYPT RUSH"
        cols = [RED, RED, ORANGE, ORANGE, YELLOW, YELLOW, ORANGE, ORANGE, RED, RED]
        x0 = W // 2 - (len(title) * 20 - 5) // 2
        for i, ch in enumerate(title):
            y = 22 + int(math.sin(t * 3 + i * 0.6) * 3)
            draw_text(surf, ch, x0 + i * 20, y, cols[i], 5)
        draw_text(surf, "A 16-BIT SURVIVAL ROGUELITE", W // 2, 56, CYAN, 1, "c")
        img = self.art.frames["player"][int(t * 4) % 2][0]
        surf.blit(pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2)), (W // 2 - 70, 98))
        items = ("START", "UPGRADES", "GRIMOIRE", "QUIT")
        for i, it in enumerate(items):
            sel = i == self.menu_i
            y = 82 + i * 17
            draw_text(surf, it, W // 2 + 4, y, YELLOW if sel else GRAY, 2, "c")
            if sel:
                draw_text(surf, ">", W // 2 - 50 + int(math.sin(t * 8) * 2), y, YELLOW, 2)
        s = self.save
        draw_text(surf, "GOLD %d   BEST %s   KILLS %d   WINS %d" % (s["gold"], fmt_time(s["best_time"]), s["best_kills"], s["wins"]),
                  W // 2, H - 26, WHITE, 1, "c")
        hint = "DRAG LEFT TO MOVE   AUTO-FIRE   TAP II TO PAUSE" if self.is_mobile else "WASD MOVE   AUTO-FIRE   P PAUSE   M MUTE   F11 FULLSCREEN"
        draw_text(surf, hint, W // 2, H - 14, GRAY, 1, "c")

    def draw_mode_select(self, surf):
        self.draw_floor(surf, int(self.anim * 6), 0)
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "SELECT MODE", W // 2, H // 2 - 68, YELLOW, 3, "c")
        unlocked = self.save.get("wins", 0) > 0
        top = H // 2 - 38
        x, width, height = 36, W - 72, 36
        for i in range(2):
            y = top + i * 44
            selected = i == self.mode_i
            pygame.draw.rect(surf, (50, 42, 90) if selected else (30, 26, 48),
                             (x, y, width, height))
            pygame.draw.rect(surf, YELLOW if selected else DGRAY,
                             (x, y, width, height), 2 if selected else 1)
            if i == 0:
                draw_text(surf, "STANDARD", W // 2, y + 11,
                          WHITE if selected else GRAY, 2, "c")
            elif unlocked:
                draw_text(surf, "INFINITY", W // 2, y + 11,
                          WHITE if selected else GRAY, 2, "c")
            else:
                draw_text(surf, "INFINITY LOCKED", W // 2, y + 4,
                          GRAY, 2, "c")
                draw_text(surf, "WIN STANDARD TO UNLOCK", W // 2, y + 24,
                          GRAY, 1, "c")
        draw_text(surf, "UP/DOWN SELECT  ENTER PLAY  ESC BACK",
                  W // 2, H - 16, GRAY, 1, "c")

    def draw_grimoire(self, surf):
        surf.fill(BLACK)
        self.draw_floor(surf, int(self.anim * 4), 0)
        surf.blit(self.art.dim, (0, 0))

        draw_text(surf, "<", 8, 8, YELLOW, 2)
        draw_text(surf, "GRIMOIRE", W // 2, 5, YELLOW, 2, "c")

        tab_names = ("SKILLS", "SUPERS")
        tab_width = W // 2
        for tab_i, tab_name in enumerate(tab_names):
            x = tab_i * tab_width
            selected = tab_i == self.grimoire_tab
            pygame.draw.rect(surf, (50, 42, 90) if selected else (30, 26, 48),
                             (x + 8, 18, tab_width - 16, 24))
            pygame.draw.rect(surf, YELLOW if selected else DGRAY,
                             (x + 8, 18, tab_width - 16, 24), 1)
            draw_text(surf, tab_name, x + tab_width // 2, 27,
                      YELLOW if selected else GRAY, 1, "c")

        kind = "skills" if self.grimoire_tab == 0 else "supers"
        entries = grimoire_entries(self.save, kind)
        if not entries:
            draw_text(surf, "NO ENTRIES", W // 2, 90, GRAY, 2, "c")
            draw_text(surf, "ESC BACK", W // 2, H - 12, GRAY, 1, "c")
            return

        self.grimoire_i = max(0, min(self.grimoire_i, len(entries) - 1))
        visible_rows = 5
        if self.grimoire_i < self.grimoire_scroll:
            self.grimoire_scroll = self.grimoire_i
        if self.grimoire_i >= self.grimoire_scroll + visible_rows:
            self.grimoire_scroll = self.grimoire_i - visible_rows + 1
        self.grimoire_scroll = max(0, min(
            self.grimoire_scroll,
            max(0, len(entries) - visible_rows),
        ))

        for row in range(visible_rows):
            index = self.grimoire_scroll + row
            if index >= len(entries):
                break
            entry = entries[index]
            y = 44 + row * 24
            selected = index == self.grimoire_i
            if selected:
                pygame.draw.rect(surf, (50, 42, 90), (8, y, 148, 22))
                pygame.draw.rect(surf, YELLOW, (8, y, 148, 22), 1)
            name = entry["name"]
            if len(name) > 14:
                name = name[:14]
            name_color = YELLOW if selected else (
                GREEN if entry["status"] in ("UNLOCKED", "MAXED") else
                CYAN if entry["status"] == "DISCOVERED" else GRAY
            )
            draw_text(surf, name, 14, y + 5, name_color, 1)
            draw_text(surf, entry["status"], 150, y + 5,
                      WHITE if selected else GRAY, 1, "r")

        entry = entries[self.grimoire_i]
        detail_x = 164
        pygame.draw.rect(surf, (30, 26, 48), (detail_x, 44, W - detail_x - 8, 112))
        pygame.draw.rect(surf, DGRAY, (detail_x, 44, W - detail_x - 8, 112), 1)
        draw_text(surf, entry["name"], W - 14, 50, YELLOW, 1, "r")
        draw_text(surf, entry["status"], detail_x + 6, 62,
                  GREEN if entry["status"] in ("UNLOCKED", "MAXED", "DISCOVERED") else GRAY, 1)
        if kind == "skills":
            category = str(entry["kind"]).upper()
            draw_text(surf, category, detail_x + 6, 74, CYAN, 1)
            tags = entry["tags"]
            if tags:
                draw_text(surf, " ".join(tags).upper()[:21], detail_x + 6, 86, GRAY, 1)
            desc_y = 98
            for line in entry["desc"][:4]:
                draw_text(surf, str(line).upper()[:21], detail_x + 6, desc_y, WHITE, 1)
                desc_y += 10
            if entry["status"] == "LOCKED":
                draw_text(surf, "LOCKED ENTRY", detail_x + 6, 138, RED, 1)
            elif entry["status"] == "MAXED":
                draw_text(surf, "MAX LEVEL", detail_x + 6, 138, GREEN, 1)
        else:
            if entry["status"] == "LOCKED":
                draw_text(surf, "NEEDS: ??? + ???", detail_x + 6, 74, GRAY, 1)
                draw_text(surf, "DISCOVER TO UNLOCK", detail_x + 6, 86, GRAY, 1)
            else:
                draw_text(surf, "SUPER ABILITY", detail_x + 6, 74, PINK, 1)
                req_y = 86
                for req_id, required in entry["requires"].items():
                    req_name = str(req_id).upper().replace("_", " ")
                    draw_text(surf, "%s %s" % (req_name, required),
                              detail_x + 6, req_y, CYAN, 1)
                    req_y += 10
                draw_text(surf, "LVL %d" % entry["min_player_level"],
                          detail_x + 6, req_y, YELLOW, 1)
            desc_y = 118
            for line in entry["desc"][:2]:
                draw_text(surf, str(line).upper()[:21], detail_x + 6, desc_y, WHITE, 1)
                desc_y += 10
        draw_text(surf, "ESC BACK", W // 2, H - 12, GRAY, 1, "c")

    def draw_shop(self, surf):
        surf.fill(BLACK)
        self.draw_floor(surf, int(self.anim * 6), 0)
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "UPGRADES", W // 2, 8, YELLOW, 3, "c")
        draw_text(surf, "GOLD %d" % self.save["gold"], W // 2, 30, WHITE, 1, "c")
        for i, (key, name, desc, mx, cost) in enumerate(META):
            y = 42 + i * 17
            lvl = self.save["meta"].get(key, 0)
            sel = i == self.shop_i
            if sel:
                pygame.draw.rect(surf, (50, 42, 90), (30, y - 3, W - 60, 15))
                pygame.draw.rect(surf, YELLOW, (30, y - 3, W - 60, 15), 1)
            draw_text(surf, name, 38, y, YELLOW if sel else WHITE, 1)
            for j in range(mx if mx <= 10 else 10):
                pygame.draw.rect(surf, CYAN if j < lvl else DGRAY, (112 + j * 7, y, 5, 6))
            if lvl >= mx:
                draw_text(surf, "MAX", W - 38, y, GREEN, 1, "r")
            else:
                price = cost(lvl)
                draw_text(surf, "%d" % price, W - 38, y, WHITE if self.save["gold"] >= price else RED, 1, "r")
        draw_text(surf, META[self.shop_i][2], W // 2, H - 34, CYAN, 1, "c")
        draw_text(surf, "W/S SELECT   ENTER BUY   ESC BACK", W // 2, H - 16, GRAY, 1, "c")

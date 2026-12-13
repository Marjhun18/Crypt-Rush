from ...shared import *
from ...entities import *
from .content import META
from ..role2_justin_skills.content import SKILLS, SUPERS
from .save import DEFAULT_SAVE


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
    def apply_settings(self):
        self.audio.set_music_volume(self._setting_value("music_volume"))
        self.audio.set_sfx_volume(self._setting_value("sfx_volume"))

    def _setting_value(self, key):
        settings = self.save.get("settings", {})
        defaults = DEFAULT_SAVE["settings"]
        if not isinstance(settings, dict):
            return defaults[key]
        value = settings.get(key, defaults[key])
        if key in ("music_volume", "sfx_volume"):
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or isinstance(value, float) and not math.isfinite(value)):
                return defaults[key]
            return float(clamp(value, 0.0, 1.0))
        if key in ("screen_shake", "flash"):
            return value if isinstance(value, bool) else defaults[key]
        return value

    def _save_settings(self):
        self.apply_settings()
        self.settings_save_failed = not write_save(self.save)
        return not self.settings_save_failed

    def reset_settings(self):
        settings = self.save.get("settings", {})
        if not isinstance(settings, dict):
            settings = {}
        defaults = dict(DEFAULT_SAVE["settings"])
        defaults.update({
            key: value for key, value in settings.items()
            if key not in DEFAULT_SAVE["settings"]
        })
        self.save["settings"] = defaults
        self._save_settings()

    def change_setting(self, index, direction=0, confirm=False):
        setting_keys = ("music_volume", "sfx_volume", "screen_shake", "flash")
        if index == 4:
            if confirm:
                self.reset_settings()
            return
        if not 0 <= index < len(setting_keys):
            return

        key = setting_keys[index]
        current = self._setting_value(key)
        if key in ("music_volume", "sfx_volume"):
            if direction == 0:
                direction = 1
            updated = round(clamp(current + direction * 0.1, 0.0, 1.0), 2)
        else:
            updated = not current
        settings = self.save.get("settings")
        if not isinstance(settings, dict):
            settings = dict(DEFAULT_SAVE["settings"])
            self.save["settings"] = settings
        settings[key] = updated
        self._save_settings()
        self.audio.play("select")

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
        draw_text(surf, "THE DEAD DO NOT REST", W // 2, 56, CYAN, 1, "c")
        img = self.art.frames["player"][int(t * 4) % 2][0]
        surf.blit(pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2)), (W // 2 - 125, 98))
        items = ("START", "UPGRADES", "GRIMOIRE", "RECORDS", "SETTINGS", "QUIT")
        for i, it in enumerate(items):
            sel = i == self.menu_i
            y = 72 + i * 11
            draw_text(surf, it, W // 2 + 4, y, YELLOW if sel else GRAY, 1, "c")
            if sel:
                draw_text(surf, ">", W // 2 - 50 + int(math.sin(t * 8) * 2), y, YELLOW, 1)
        s = self.save
        draw_text(surf, "GOLD %d   BEST %s   KILLS %d   WINS %d" % (s["gold"], fmt_time(s["best_time"]), s["best_kills"], s["wins"]),
                  W // 2, H - 26, WHITE, 1, "c")
        hint = "DRAG LEFT TO MOVE   AUTO-FIRE   TAP II TO PAUSE" if self.is_mobile else "WASD MOVE   AUTO-FIRE   P PAUSE   M MUTE   F11 FULLSCREEN"
        draw_text(surf, hint, W // 2, H - 14, GRAY, 1, "c")

    def draw_records(self, surf):
        surf.fill(BLACK)
        self.draw_floor(surf, int(self.anim * 4), 0)
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "<", 8, 8, YELLOW, 2)
        draw_text(surf, "RECORDS", W // 2, 8, YELLOW, 2, "c")

        records = self.save.get("records", {})
        if not isinstance(records, dict):
            records = {}
        standard = records.get("standard", {})
        infinity = records.get("infinity", {})
        if not isinstance(standard, dict):
            standard = {}
        if not isinstance(infinity, dict):
            infinity = {}
        runs = self.save.get("runs", 0)
        if not isinstance(runs, int) or isinstance(runs, bool) or runs < 0:
            runs = 0
        wins = standard.get("wins", 0)
        if not isinstance(wins, int) or isinstance(wins, bool) or wins < 0:
            wins = 0
        defeats = max(0, runs - wins)

        def display_time(value):
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) or value < 0):
                return "--:--"
            return fmt_time(value)

        def display_count(value):
            if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                return str(value)
            return "0"

        rows = [
            ("TOTAL RUNS", str(runs)),
            ("VICTORIES", str(wins)),
            ("DEFEATS", str(defeats)),
            ("STANDARD SCORE", display_count(standard.get("best_score", 0))),
            ("BEST TIME", display_time(standard.get("best_time", 0.0))),
            ("BEST KILLS", display_count(standard.get("best_kills", 0))),
            ("FASTEST WIN", display_time(standard.get("fastest_win", 0.0))
             if standard.get("fastest_win", 0) else "--:--"),
            ("INFINITY SCORE", display_count(infinity.get("best_score", 0))),
            ("INFINITY ROUND", display_count(infinity.get("best_round", 0))),
            ("GOLD HELD", display_count(self.save.get("gold", 0))),
        ]
        if runs == 0:
            draw_text(surf, "NO RUNS YET", W // 2, 36, CYAN, 1, "c")
        for i, (label, value) in enumerate(rows):
            y = 40 + i * 11
            draw_text(surf, label, W // 2 - 8, y, GRAY, 1, "r")
            draw_text(surf, value, W // 2 + 8, y, WHITE, 1)
        draw_text(surf, "ESC BACK", W // 2, H - 10, GRAY, 1, "c")

    def draw_settings(self, surf):
        surf.fill(BLACK)
        self.draw_floor(surf, int(self.anim * 4), 0)
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "<", 8, 8, YELLOW, 2)
        draw_text(surf, "SETTINGS", W // 2, 8, YELLOW, 2, "c")

        rows = (
            ("MUSIC", "< %d%% >" % round(self._setting_value("music_volume") * 100)),
            ("SFX", "< %d%% >" % round(self._setting_value("sfx_volume") * 100)),
            ("SCREEN SHAKE", "ON" if self._setting_value("screen_shake") else "OFF"),
            ("FLASH", "ON" if self._setting_value("flash") else "OFF"),
            ("RESET DEFAULTS", ""),
        )
        for i, (label, value) in enumerate(rows):
            y = 38 + i * 25
            selected = i == self.settings_i
            pygame.draw.rect(surf, (50, 42, 90) if selected else (30, 26, 48),
                             (28, y, W - 56, 23))
            pygame.draw.rect(surf, YELLOW if selected else DGRAY,
                             (28, y, W - 56, 23), 1)
            draw_text(surf, label, 36, y + 8, YELLOW if selected else WHITE, 1)
            if value:
                draw_text(surf, value, W - 36, y + 8, CYAN, 1, "r")
        if self.settings_save_failed:
            draw_text(surf, "SAVE FAILED", W // 2, 165, RED, 1, "c")
        else:
            draw_text(surf, "CLICK SIDES / LEFT-RIGHT / ENTER",
                      W // 2, 165, GRAY, 1, "c")

    def draw_mode_select(self, surf):
        self.draw_floor(surf, int(self.anim * 6), 0)
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "SELECT MODE", W // 2, H // 2 - 58, YELLOW, 3, "c")
        unlocked = self.save.get("wins", 0) > 0
        top = H // 2 - 30
        x, width, height = (W - 200) // 2, 200, 28
        for i in range(2):
            y = top + i * 36
            selected = i == self.mode_i
            pygame.draw.rect(surf, (50, 42, 90) if selected else (30, 26, 48),
                             (x, y, width, height))
            pygame.draw.rect(surf, YELLOW if selected else DGRAY,
                             (x, y, width, height), 2 if selected else 1)
            if i == 0:
                draw_text(surf, "STANDARD", W // 2, y + 8,
                          WHITE if selected else GRAY, 2, "c")
            elif unlocked:
                draw_text(surf, "INFINITY", W // 2, y + 8,
                          WHITE if selected else GRAY, 2, "c")
            else:
                draw_text(surf, "INFINITY LOCKED", W // 2, y - 2,
                          GRAY, 1, "c")
                draw_text(surf, "WIN STANDARD TO UNLOCK", W // 2, y + 14,
                          GRAY, 1, "c")
        draw_text(surf, "UP/DOWN SELECT  ENTER PLAY  ESC BACK",
                  W // 2, H - 16, GRAY, 1, "c")

    def draw_grimoire(self, surf):
        surf.fill(BLACK)
        self.draw_floor(surf, int(self.anim * 4), 0)
        surf.blit(self.art.dim, (0, 0))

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
            draw_text(surf, "BACK", 8, H - 12, GRAY, 1)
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

        # A slim, always-visible position track makes long lists discoverable.
        list_top, list_bottom = 44, 164
        pygame.draw.line(surf, DGRAY, (159, list_top), (159, list_bottom), 2)
        if len(entries) > visible_rows:
            track_h = list_bottom - list_top
            thumb_h = max(12, track_h * visible_rows // len(entries))
            max_scroll = len(entries) - visible_rows
            thumb_y = list_top + (track_h - thumb_h) * self.grimoire_scroll // max_scroll
            pygame.draw.rect(surf, CYAN, (157, thumb_y, 5, thumb_h))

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
        draw_text(surf, "BACK", 8, H - 12, GRAY, 1)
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

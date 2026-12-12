from ...shared import *
from ...entities import *
from .content import META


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
        items = ("START", "UPGRADES", "QUIT")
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

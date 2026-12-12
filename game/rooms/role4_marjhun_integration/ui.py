from ...shared import *
from ...entities import *
from ...rooms.role2_justin_skills.content import UP_BY_KEY


class UIMixin:
    def draw(self):
        s = self.canvas
        st = self.state
        if st == "splash":
            self.draw_splash(s)
        elif st == "title":
            self.draw_title(s)
            if self.title_fade > 0:
                veil = pygame.Surface((W, H))
                veil.fill(BLACK)
                veil.set_alpha(int(255 * self.title_fade / 0.5))
                s.blit(veil, (0, 0))
        elif st == "modes":
            self.draw_mode_select(s)
        elif st == "shop":
            self.draw_shop(s)
        elif st == "grimoire":
            self.draw_grimoire(s)
        elif st == "records":
            self.draw_records(s)
        elif st == "settings":
            self.draw_settings(s)
        else:
            self.draw_world(s)
            self.draw_hud(s)
            if st == "levelup":
                self.draw_levelup(s)
            elif st == "pause":
                self.draw_pause(s)
            elif st in ("gameover", "victory"):
                self.draw_result(s)

    def draw_floor(self, surf, camx, camy):
        art = self.art
        tx0, ty0 = camx // 16, camy // 16
        for ty in range(ty0, (camy + H) // 16 + 1):
            for tx in range(tx0, (camx + W) // 16 + 1):
                h = ((tx * 73856093) ^ (ty * 19349663)) & 0xFFFF
                tile = art.tiles[art.variant[h % 16]]
                x, y = tx * 16 - camx, ty * 16 - camy
                surf.blit(tile, (x, y))
                if h % 61 == 0:
                    surf.blit(art.tomb, (x + 4, y - 5))

    def draw_world(self, surf):
        p, art = self.p, self.art
        shx = shy = 0
        settings = self.save.get("settings", {})
        screen_shake = settings.get("screen_shake", True) if isinstance(settings, dict) else True
        if not isinstance(screen_shake, bool):
            screen_shake = True
        if screen_shake and self.trauma > 0:
            m = self.trauma ** 2 * 7
            shx, shy = int(random.uniform(-m, m)), int(random.uniform(-m, m))
        cx, cy = int(p.x - W / 2) + shx, int(p.y - H / 2) + shy
        self.draw_floor(surf, cx, cy)

        for g in self.gems:
            x, y = int(g.x - cx), int(g.y - cy)
            if -4 < x < W + 4 and -4 < y < H + 4:
                if g.kind == "heal":
                    # Heal gem: small pink cross (no red/orange for pickups)
                    pygame.draw.rect(surf, PINK, (x - 2, y - 1, 5, 3))
                    pygame.draw.rect(surf, PINK, (x - 1, y - 2, 3, 5))
                    surf.set_at((x, y), WHITE)
                else:
                    # XP gems: light blue (small), green (medium), yellow (large) - NO RED
                    col = (110, 150, 255) if g.val < 2 else GREEN if g.val < 5 else YELLOW
                    bob = int(math.sin(self.anim * 6 + g.x) * 1)
                    # Small faceted crystal: 3px wide, 4-5px tall, dark left / base / light right facets
                    h = 4 if g.val < 2 else 5
                    dark = tuple(int(c * 0.55) for c in col)
                    light = tuple(min(255, int(c + (255 - c) * 0.55)) for c in col)
                    # Left facet (dark)
                    pygame.draw.polygon(surf, dark, ((x - 1, y - h // 2 + bob), (x, y + bob), (x - 1, y + h // 2 + bob)))
                    # Middle facet (base)
                    pygame.draw.polygon(surf, col, ((x - 1, y - h // 2 + bob), (x + 1, y + bob), (x - 1, y + h // 2 + bob)))
                    # Right facet (light)
                    pygame.draw.polygon(surf, light, ((x, y - h // 2 + bob), (x + 1, y + bob), (x, y + h // 2 + bob)))
                    # Top highlight
                    surf.set_at((x, y - h // 2 + bob), WHITE)
                    # Large gem gets sparkle on top
                    if g.val >= 5:
                        surf.set_at((x, y - h // 2 - 1 + bob), WHITE)

        es = sorted(self.enemies, key=lambda e: e.y)
        for e in es:
            if e.y <= p.y:
                self.draw_enemy(surf, e, cx, cy)
        if not (self.dying and self.end_timer is not None and self.end_timer < 1.3):
            self.draw_player(surf, cx, cy)
        for e in es:
            if e.y > p.y:
                self.draw_enemy(surf, e, cx, cy)

        # orbit blades
        if p.blades and not self.dying:
            for i in range(p.blades):
                a = self.blade_angle + i * 6.2832 / p.blades
                x, y = int(p.x + math.cos(a) * 27 - cx), int(p.y + math.sin(a) * 27 - cy)
                pygame.draw.polygon(surf, WHITE, ((x, y - 4), (x + 2, y), (x, y + 4), (x - 2, y)))
                pygame.draw.polygon(surf, CYAN, ((x, y - 2), (x + 1, y), (x, y + 2), (x - 1, y)))

        if self.nova_ring:
            r = int(self.nova_ring[0])
            maxr = self.nova_ring[1]
            fade = 1 - r / maxr
            col = (int(120 + 120 * fade), int(90 + 100 * fade), 255)
            pygame.draw.circle(surf, col, (int(p.x - cx), int(p.y - cy)), max(1, r), 2)
            if r > 6:
                pygame.draw.circle(surf, WHITE, (int(p.x - cx), int(p.y - cy)), r - 3, 1)

        for b in self.bolts:
            x, y = int(b.x - cx), int(b.y - cy)
            if -12 < x < W + 12 and -12 < y < H + 12:
                sp = math.hypot(b.vx, b.vy) or 1.0
                dx, dy = b.vx / sp, b.vy / sp
                nx, ny = -dy, dx
                # Trail: tapering segments behind the bolt
                trail = ((3, 6, (96, 160, 255)), (6, 9, (66, 112, 220)), (9, 12, (46, 74, 160)))
                if b.crit:
                    trail = ((3, 6, (255, 244, 170)), (6, 9, (226, 204, 96)), (9, 12, (150, 134, 64)))
                for a0, a1, tc in trail:
                    pygame.draw.line(surf, tc, (x - dx * a0, y - dy * a0), (x - dx * a1, y - dy * a1), 1)
                # Arrowhead (pointed dart shape)
                head = ((x + dx * 5, y + dy * 5), (x - dx * 2 + nx * 2.2, y - dy * 2 + ny * 2.2),
                        (x - dx * 0.5, y - dy * 0.5), (x - dx * 2 - nx * 2.2, y - dy * 2 - ny * 2.2))
                pygame.draw.polygon(surf, YELLOW if b.crit else CYAN, head)
                pygame.draw.polygon(surf, (190, 160, 40) if b.crit else BLUE, head, 1)
                # Bright core line
                pygame.draw.line(surf, WHITE, (x - dx * 1, y - dy * 1), (x + dx * 3, y + dy * 3), 1)
        for pt in self.parts:
            surf.fill(pt[6], (int(pt[0] - cx), int(pt[1] - cy), pt[7], pt[7]))
        for tx in self.texts:
            draw_text(surf, tx[2], tx[0] - cx, tx[1] - cy, tx[3], 1, "c")

        # Enemy projectiles LAST (after particles, texts, before vignette)
        # Danger colors: red/orange core, black outline ring, radius 4-5, pulsing
        for b in self.ebul:
            x, y = int(b[0] - cx), int(b[1] - cy)
            kind = b[6] if len(b) > 6 else "boss"
            # Determine core color based on projectile kind
            if kind == "spit":
                core = CYAN
                outline = (0, 60, 60)  # dark cyan
                # Spitter bullets: smaller, radius 2-3
                pulse = int(self.anim * 12) % 2
                r = 2 + pulse
            elif kind == "bone":
                core = WHITE
                outline = DGRAY
                pulse = int(self.anim * 12) % 2
                r = 4 + pulse
            elif kind == "silk":
                core = PINK
                outline = (80, 20, 50)  # dark pink
                pulse = int(self.anim * 12) % 2
                r = 4 + pulse
            else:
                # Standard enemy bullet / boss: red/orange core with black outline
                core = ORANGE
                outline = BLACK
                pulse = int(self.anim * 12) % 2
                r = 4 + pulse
            # Black outline ring (1px)
            pygame.draw.circle(surf, outline, (x, y), r + 1)
            # Core
            pygame.draw.circle(surf, core, (x, y), r)
            # Inner highlight
            pygame.draw.circle(surf, WHITE if kind in ("spit", "bone") else YELLOW, (x, y), max(1, r - 2))

        if self.active_twist:
            surf.blit(art.fast_round_tint, (0, 0))
        surf.blit(art.vignette, (0, 0))
        flash_enabled = settings.get("flash", True) if isinstance(settings, dict) else True
        if not isinstance(flash_enabled, bool):
            flash_enabled = True
        if flash_enabled and self.flash_t > 0:
            art.white.set_alpha(int(255 * clamp(self.flash_t, 0, 1) * 0.8))
            surf.blit(art.white, (0, 0))

    def draw_player(self, surf, cx, cy):
        p, art = self.p, self.art
        if p.iframes > 0 and int(p.iframes * 18) % 2 == 0:
            return
        idx = int(p.walk * 8) % 2 if p.moving else 0
        img = art.frames["player"][idx][0 if p.face > 0 else 1]
        x, y = int(p.x - cx), int(p.y - cy)
        bob = -1 if (p.moving and idx == 1) else 0
        sh = art.shadows[6]
        surf.blit(sh, (x - sh.get_width() // 2, y + 5))
        surf.blit(img, (x - img.get_width() // 2, y - img.get_height() // 2 + bob))

    def draw_enemy(self, surf, e, cx, cy):
        art = self.art
        x, y = int(e.x - cx), int(e.y - cy)
        if x < -40 or x > W + 40 or y < -40 or y > H + 40:
            return
        k = e.kind
        idx = int(e.t * (10 if k == "bat" else 4 if k == "ooze" else 5)) % 2 if k != "boss" else 0
        bank = art.flash if e.flash > 0 else art.frames
        sprite_key = getattr(e, "sprite_key", k)
        img = bank[sprite_key][idx][0 if e.face > 0 else 1]
        w, h = img.get_size()
        bob = int(math.sin(e.t * 6) * 2) if k == "bat" else 0
        if k == "boss":
            bob = int(math.sin(e.t * 2) * 2)
        sh = art.shadows[16 if k == "boss" else e.r if e.r in art.shadows else 6]
        if k != "bat":
            surf.blit(sh, (x - sh.get_width() // 2, y + h // 2 - 3))
        if e.telegraph_timer > 0:
            end_x = int(x + math.cos(e.telegraph_angle) * e.telegraph_range)
            end_y = int(y + math.sin(e.telegraph_angle) * e.telegraph_range)
            if getattr(e, "telegraph_shape", "line") == "ring":
                pygame.draw.circle(surf, WHITE, (x, y), e.telegraph_range, 1)
            else:
                telegraph_color = PINK if getattr(e, "pending_attack", None) == "silk_fan" else YELLOW
                pygame.draw.line(surf, telegraph_color, (x, y), (end_x, end_y), 1)
                pygame.draw.circle(surf, telegraph_color, (end_x, end_y), 2, 1)
        surf.blit(img, (x - w // 2, y - h // 2 + bob))

    def draw_hud(self, surf):
        p = self.p
        # HP
        draw_bar(surf, 6, 6, 70, 8, p.hp / p.maxhp, RED)
        draw_text(surf, "HP %d/%d" % (math.ceil(max(0, p.hp)), p.maxhp), 9, 7, WHITE, 1)
        draw_text(surf, "LV %d" % p.level, 6, 18, YELLOW, 1)
        # timer (center top)
        draw_text(surf, fmt_time(self.time), W // 2, 5, WHITE, 2, "c")
        # FPS display (if enabled)
        if self.settings.get("show_fps", False):
            fps = int(self.clock.get_fps()) if hasattr(self, 'clock') and self.clock else 0
            draw_text(surf, "FPS %d" % fps, W - 6, 5, YELLOW, 1, "r")
        # kills (right top, below timer/FPS to avoid pause button)
        kill_y = 16 if not self.settings.get("show_fps", False) else 12
        draw_text(surf, "KILLS %d" % self.kills, W - 6, kill_y, WHITE, 1, "r")
        if self.p.revive:
            draw_text(surf, "REVIVE READY", W - 6, 24, CYAN, 1, "r")
        if self.active_twist and self.twist_timer > 0:
            draw_text(surf, "%s %02dS" % (self.active_twist["name"], math.ceil(self.twist_timer)),
                      W // 2, 17, YELLOW, 1, "c")
        # xp bar
        pygame.draw.rect(surf, BLACK, (0, H - 5, W, 5))
        pygame.draw.rect(surf, (40, 60, 120), (0, H - 4, W, 3))
        pygame.draw.rect(surf, CYAN, (0, H - 4, int(W * p.xp / p.need), 3))
        pygame.draw.rect(surf, WHITE, (0, H - 4, int(W * p.xp / p.need), 1))
        # upgrade icons with level - new 14x14 icons in badge layout
        x = 6
        for key, lv in p.upg.items():
            u = UP_BY_KEY[key]
            # Badge: black bg -> colored border -> dark inner -> 14x14 icon -> level number
            pygame.draw.rect(surf, BLACK, (x - 1, H - 24, 18, 18))
            pygame.draw.rect(surf, u["col"], (x, H - 23, 16, 16))
            pygame.draw.rect(surf, (30, 26, 52), (x + 1, H - 22, 14, 14))
            icon = self.art.icons.get(key)
            if icon:
                surf.blit(icon, (x + 1, H - 22))
            draw_text(surf, str(lv), x + 10, H - 16, WHITE, 1)
            x += 19
        # boss bar
        if self.boss and not self.boss.dead:
            draw_bar(surf, W // 2 - 60, 24, 120, 5, self.boss.hp / self.boss.maxhp, PURPLE)
            draw_text(surf, self.boss.name, W // 2, 31, PINK, 1, "c")
        if self.banner:
            t = self.banner[1]
            if t > 0.3 or int(t * 20) % 2 == 0:
                draw_text(surf, self.banner[0], W // 2, 46, self.banner[2], 2, "c")
        # Mobile: joystick and pause button
        if self.is_mobile:
            self.draw_mobile_hud(surf)

    def draw_mobile_hud(self, surf):
        """Draw mobile-specific HUD: fixed-position joystick and pause button."""
        # Joystick - fixed position after first touch
        if self.joystick_pos is not None:
            jx, jy = self.joystick_pos
        else:
            # Default position: lower-left
            jx, jy = 32, H - 32
        r = self.joystick_radius if hasattr(self, 'joystick_radius') else 28
        # Base ring
        pygame.draw.circle(surf, (50, 48, 70), (int(jx), int(jy)), r, 2)
        pygame.draw.circle(surf, (80, 76, 100), (int(jx), int(jy)), r - 2, 1)
        # Center dot
        pygame.draw.circle(surf, (120, 116, 150), (int(jx), int(jy)), 4)
        # Knob (moves with touch)
        if self.touch_origin is not None and self.touch_pos is not None:
            dx = self.touch_pos[0] - self.touch_origin[0]
            dy = self.touch_pos[1] - self.touch_origin[1]
            length = math.hypot(dx, dy)
            if length > 0:
                max_r = r - 6
                dx = dx / length * min(length, max_r)
                dy = dy / length * min(length, max_r)
                pygame.draw.circle(surf, (200, 196, 230), (int(jx + dx), int(jy + dy)), max(6, r // 4))
        # Pause button (top-right, larger)
        px, py = W - 32, 20
        pygame.draw.rect(surf, (50, 48, 70), (px - 18, py - 18, 36, 36), border_radius=4)
        pygame.draw.rect(surf, (80, 76, 100), (px - 16, py - 16, 32, 32), 2, border_radius=4)
        # Pause icon (two bars)
        pygame.draw.rect(surf, WHITE, (px - 8, py - 10, 5, 20))
        pygame.draw.rect(surf, WHITE, (px + 3, py - 10, 5, 20))

    def draw_pause(self, surf):
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "PAUSED", W // 2, 40, WHITE, 4, "c")
        # Mobile-friendly buttons
        btn_w, btn_h = W - 60, 32
        btn_x = 30
        # Continue button
        cy = int(H * 0.3)
        pygame.draw.rect(surf, (40, 60, 40), (btn_x, cy, btn_w, btn_h), border_radius=6)
        pygame.draw.rect(surf, GREEN, (btn_x, cy, btn_w, btn_h), 2, border_radius=6)
        draw_text(surf, "CONTINUE", W // 2, cy + btn_h // 2, WHITE, 2, "c")
        # Settings button
        sy = int(H * 0.48)
        pygame.draw.rect(surf, (40, 40, 60), (btn_x, sy, btn_w, btn_h), border_radius=6)
        pygame.draw.rect(surf, CYAN, (btn_x, sy, btn_w, btn_h), 2, border_radius=6)
        draw_text(surf, "SETTINGS", W // 2, sy + btn_h // 2, WHITE, 2, "c")
        # Give Up button
        gy = int(H * 0.66)
        pygame.draw.rect(surf, (60, 30, 30), (btn_x, gy, btn_w, btn_h), border_radius=6)
        pygame.draw.rect(surf, RED, (btn_x, gy, btn_w, btn_h), 2, border_radius=6)
        draw_text(surf, "GIVE UP (KEEP GOLD)", W // 2, gy + btn_h // 2, YELLOW, 2, "c")
        # Hint
        draw_text(surf, "TAP OUTSIDE TO RESUME", W // 2, H - 20, GRAY, 1, "c")

    def draw_settings(self, surf):
        surf.blit(self.art.dim, (0, 0))
        draw_text(surf, "SETTINGS", W // 2, 24, WHITE, 4, "c")
        s = self.settings
        slider_x = 40
        slider_w = W - 80
        slider_h = 20
        slider_y_start = int(H * 0.15)
        # Volume sliders
        labels = [
            ("MASTER VOLUME", "master_volume"),
            ("MUSIC VOLUME", "music_volume"),
            ("SFX VOLUME", "sfx_volume"),
        ]
        for i, (label, key) in enumerate(labels):
            y = slider_y_start + i * (slider_h + 14)
            draw_text(surf, label, W // 2, y - 14, WHITE, 1, "c")
            pygame.draw.rect(surf, (40, 40, 60), (slider_x, y, slider_w, slider_h), border_radius=4)
            fill_w = int(slider_w * s[key])
            pygame.draw.rect(surf, CYAN, (slider_x, y, fill_w, slider_h), border_radius=4)
            kx = slider_x + fill_w
            pygame.draw.circle(surf, WHITE, (kx, y + slider_h // 2), 8)
            pygame.draw.circle(surf, CYAN, (kx, y + slider_h // 2), 6)
            draw_text(surf, "%d%%" % int(s[key] * 100), slider_x + slider_w + 10, y + 2, GRAY, 1)
        # Joystick size slider
        joy_y = slider_y_start + 3 * (slider_h + 14)
        draw_text(surf, "JOYSTICK SIZE", W // 2, joy_y - 14, WHITE, 1, "c")
        pygame.draw.rect(surf, (40, 40, 60), (slider_x, joy_y, slider_w, slider_h), border_radius=4)
        joy_val = (s["joystick_size"] - 16) / 32.0
        joy_fill = int(slider_w * joy_val)
        pygame.draw.rect(surf, YELLOW, (slider_x, joy_y, joy_fill, slider_h), border_radius=4)
        kx = slider_x + joy_fill
        pygame.draw.circle(surf, WHITE, (kx, joy_y + slider_h // 2), 8)
        pygame.draw.circle(surf, YELLOW, (kx, joy_y + slider_h // 2), 6)
        draw_text(surf, "%dpx" % s["joystick_size"], slider_x + slider_w + 10, joy_y + 2, GRAY, 1)
        # Toggles
        toggle_y = slider_y_start + 4 * (slider_h + 14)
        # Show FPS toggle
        draw_text(surf, "SHOW FPS", W // 2, toggle_y - 14, WHITE, 1, "c")
        tb_x = slider_x
        tb_w = 60
        pygame.draw.rect(surf, (40, 40, 60), (tb_x, toggle_y, tb_w, slider_h), border_radius=4)
        if s.get("show_fps", False):
            pygame.draw.rect(surf, GREEN, (tb_x + 2, toggle_y + 2, tb_w - 4, slider_h - 4), border_radius=3)
            draw_text(surf, "ON", tb_x + tb_w // 2, toggle_y + 2, WHITE, 1, "c")
        else:
            draw_text(surf, "OFF", tb_x + tb_w // 2, toggle_y + 2, GRAY, 1, "c")
        # Low FX toggle
        low_y = toggle_y + slider_h + 14
        draw_text(surf, "LOW FX (MOBILE)", W // 2, low_y - 14, WHITE, 1, "c")
        pygame.draw.rect(surf, (40, 40, 60), (tb_x, low_y, tb_w, slider_h), border_radius=4)
        if s.get("low_fx", True):
            pygame.draw.rect(surf, GREEN, (tb_x + 2, low_y + 2, tb_w - 4, slider_h - 4), border_radius=3)
            draw_text(surf, "ON", tb_x + tb_w // 2, low_y + 2, WHITE, 1, "c")
        else:
            draw_text(surf, "OFF", tb_x + tb_w // 2, low_y + 2, GRAY, 1, "c")
        # Back button
        by = H - 30
        btn_w, btn_h = 80, 24
        bx = (W - btn_w) // 2
        pygame.draw.rect(surf, (60, 40, 40), (bx, by, btn_w, btn_h), border_radius=4)
        pygame.draw.rect(surf, RED, (bx, by, btn_w, btn_h), 2, border_radius=4)
        draw_text(surf, "BACK", W // 2, by + btn_h // 2, WHITE, 2, "c")
        draw_text(surf, "DRAG SLIDERS  TAP TOGGLES  TAP BACK TO SAVE", W // 2, H - 10, GRAY, 1, "c")

    def draw_result(self, surf):
        r = self.result
        surf.blit(self.art.dim, (0, 0))
        if r["won"]:
            draw_text(surf, "VICTORY!", W // 2, 20, YELLOW, 5, "c")
            draw_text(surf, "THE LICH IS DUST", W // 2, 52, PINK, 1, "c")
        else:
            draw_text(surf, "YOU DIED", W // 2, 20, RED, 5, "c")
            draw_text(surf, "THE CRYPT CLAIMS ANOTHER", W // 2, 52, GRAY, 1, "c")
        rows = [("SURVIVED", fmt_time(r["time"]) + ("  NEW BEST!" if r["new_time"] else "")),
                ("KILLS", "%d%s" % (r["kills"], "  NEW BEST!" if r["new_kills"] else "")),
                ("LEVEL", str(r["level"])),
                ("GOLD EARNED", "+%d" % r["gold"]),
                ("TOTAL GOLD", str(self.save["gold"]))]
        for i, (a, b) in enumerate(rows):
            y = 70 + i * 12
            draw_text(surf, a, W // 2 - 8, y, GRAY, 1, "r")
            draw_text(surf, b, W // 2 + 8, y, YELLOW if "GOLD" in a else WHITE, 1)
        if self.state_t > 0.8 and int(self.anim * 2) % 2 == 0:
            if r["won"] and r.get("mode") == "standard":
                draw_text(surf, "C - CONTINUE INFINITY", W // 2, H - 32, CYAN, 1, "c")
                draw_text(surf, "ENTER - AGAIN     ESC - MENU", W // 2, H - 18, WHITE, 1, "c")
            else:
                draw_text(surf, "ENTER - TRY AGAIN     ESC - MENU", W // 2, H - 22, WHITE, 1, "c")

    def draw_splash(self, surf):
        surf.fill(BLACK)
        iw, ih = self.splash_image.get_size()
        scale = min(W / iw, H / ih)
        size = (max(1, int(iw * scale)), max(1, int(ih * scale)))
        image = pygame.transform.scale(self.splash_image, size)
        surf.blit(image, ((W - size[0]) // 2, (H - size[1]) // 2))
        # Quick black fade-in, brief studio hold, then a short fade to black.
        t = self.intro_t
        if t < 0.5:
            alpha = round(255 * (1.0 - t / 0.5))
        elif t < 2.0:
            alpha = 0
        elif t < 2.5:
            alpha = round(255 * ((t - 2.0) / 0.5))
        else:
            alpha = 255
        if alpha:
            veil = pygame.Surface((W, H))
            veil.fill(BLACK)
            veil.set_alpha(alpha)
            surf.blit(veil, (0, 0))

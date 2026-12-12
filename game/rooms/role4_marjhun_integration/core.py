from ...shared import *
from ...entities import *
from ...art import Art
from ...audio import Audio
from ...rooms.role1_onnillou_meta.content import META
from ...rooms.role1_onnillou_meta.menu import grimoire_entries


class CoreMixin:
    def __init__(self):
        # Detect mobile BEFORE pygame.init() so we can set proper flags
        self.is_mobile = (sys.platform == "android" or
                          bool(os.environ.get("ANDROID_APP_PATH") or os.environ.get("ANDROID_ARGUMENT")))
        # Force landscape orientation on Android BEFORE pygame.init()
        if self.is_mobile:
            os.environ.setdefault("SDL_ORIENTATIONS", "LandscapeLeft LandscapeRight")
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("CRYPT RUSH")
        # Fullscreen landscape on Android, resizable window on desktop
        flags = pygame.FULLSCREEN | pygame.SCALED if self.is_mobile else pygame.RESIZABLE | pygame.SCALED
        self.window = pygame.display.set_mode((W * SCALE, H * SCALE), flags)
        self.canvas = pygame.Surface((W, H))
        self.clock = pygame.time.Clock()
        self.art = Art()
        try:
            pygame.display.set_icon(self.art.icon)
        except pygame.error:
            pass
        self.audio = Audio()
        # Double-check with SDL driver after init
        if pygame.display.get_driver() == "android":
            self.is_mobile = True
        self.save = load_save()
        self.settings_i = 0
        self.settings_save_failed = False
        self.apply_settings()
        self.state = "splash"
        self.intro_t = 0.0
        self.title_fade = 0.0
        splash_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "somehow_studios.jpg")
        try:
            self.splash_image = pygame.image.load(splash_path).convert()
        except (pygame.error, OSError):
            self.splash_image = None
        self.state_t = 0.0
        self.menu_i = 0
        self.mode_i = 0
        self.shop_i = 0
        self.grimoire_tab = 0
        self.grimoire_i = 0
        self.grimoire_scroll = 0
        self.anim = 0.0
        self.real_dt = 1 / 60
        # Finger input is kept in the same 320x180 virtual coordinate space as
        # the game, so SDL's scaled/letterboxed display works on any aspect ratio.
        self.touch_id = None
        self.touch_origin = None
        self.touch_pos = None
        self.joystick_pos = None  # Fixed joystick position (set on first drag)
        self.joystick_radius = 28  # Larger joystick
        self.title_bats = [[random.uniform(0, W), random.uniform(20, H - 20), random.uniform(20, 50),
                            random.uniform(0, 6.28)] for _ in range(7)]
        self.p = None
        self.result = {}
        self.choices, self.sel = [], 0
        # Settings
        self.settings = {
            "master_volume": 0.7,
            "music_volume": 0.6,
            "sfx_volume": 0.8,
            "joystick_size": 28,
            "show_fps": False,
            "low_fx": True,  # Reduce particles on mobile
        }
        self.load_settings()
        self.apply_settings()
        self.new_run(start=False)

    def load_settings(self):
        s = self.save.get("settings")
        if isinstance(s, dict):
            for k, v in s.items():
                if k in self.settings:
                    self.settings[k] = v
            self.joystick_radius = self.settings.get("joystick_size", 28)

    def save_settings(self):
        self.save["settings"] = self.settings.copy()
        write_save(self.save)

    def apply_settings(self):
        self.audio.set_master_volume(self.settings["master_volume"])
        self.audio.set_music_volume(self.settings["music_volume"])
        self.audio.set_sfx_volume(self.settings["sfx_volume"])
        self.joystick_radius = self.settings["joystick_size"]
        # Performance: cap particles/texts on mobile
        if self.settings.get("low_fx", True):
            self.max_parts = 80
            self.max_texts = 30
        else:
            self.max_parts = 200
            self.max_texts = 80

    def resize_playfield(self, ww, wh):
        old_w, old_h = W, H
        aspect = ww / max(1, wh)
        if aspect >= (320 / 180):
            new_h = 180
            new_w = max(320, round(new_h * aspect))
        else:
            new_w = 320
            new_h = max(180, round(new_w / max(0.1, aspect)))
        if (new_w, new_h) == (old_w, old_h):
            return
        # Keep every module's imported dimensions in sync with the dynamic canvas.
        for mod in tuple(sys.modules.values()):
            namespace = getattr(mod, "__dict__", {})
            if namespace.get("W") == old_w and namespace.get("H") == old_h and mod.__name__.startswith("game"):
                namespace["W"], namespace["H"] = new_w, new_h
        self.canvas = pygame.Surface((new_w, new_h))
        if hasattr(self, "art"):
            self.art.resize(new_w, new_h)
        if self.p is not None:
            self.p.x += (new_w - old_w) / 2
            self.p.y += (new_h - old_h) / 2

    def present(self):
        ww, wh = self.window.get_size()
        self.resize_playfield(ww, wh)
        frame = pygame.transform.scale(self.canvas, (ww, wh))
        self.window.blit(frame, (0, 0))
        pygame.display.flip()
    def set_state(self, name):
        self.state = name
        self.state_t = 0.0

    def run(self):
        self.audio.music("calm")
        while True:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.step(dt)

    def step(self, dt):
        """One frame: input -> update -> draw -> present."""
        self.real_dt = dt
        self.state_t += dt
        self.anim += dt
        if self.state == "splash":
            self.intro_t += dt
            if self.intro_t >= 2.5:
                self.set_state("title")
                self.title_fade = 0.5
        elif self.title_fade > 0:
            self.title_fade = max(0.0, self.title_fade - dt)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.quit()
            elif ev.type == pygame.KEYDOWN:
                self.on_key(ev.key)
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                window_w, window_h = self.window.get_size()
                mx = ev.pos[0] * W // max(1, window_w)
                my = ev.pos[1] * H // max(1, window_h)
                self.on_mouse_down(mx, my)
            elif ev.type == pygame.FINGERDOWN:
                self.on_finger_down(ev)
            elif ev.type == pygame.FINGERMOTION and ev.finger_id == self.touch_id:
                self.touch_pos = self.finger_coords(ev)
            elif ev.type == pygame.FINGERUP and ev.finger_id == self.touch_id:
                self.touch_id = self.touch_origin = self.touch_pos = None
            elif ev.type == pygame.WINDOWFOCUSLOST and self.state == "play":
                self.set_state("pause")
        if self.state == "play":
            self.update_play(dt)
        self.draw()
        self.present()

    def quit(self):
        write_save(self.save)
        pygame.quit()
        sys.exit()

    def get_move(self):
        k = pygame.key.get_pressed()
        mx = int(bool(k[pygame.K_d] or k[pygame.K_RIGHT])) - int(bool(k[pygame.K_a] or k[pygame.K_LEFT]))
        my = int(bool(k[pygame.K_s] or k[pygame.K_DOWN])) - int(bool(k[pygame.K_w] or k[pygame.K_UP]))
        if self.touch_origin is not None and self.touch_pos is not None:
            dx = self.touch_pos[0] - self.touch_origin[0]
            dy = self.touch_pos[1] - self.touch_origin[1]
            length = math.hypot(dx, dy)
            # Use joystick_radius for deadzone and max distance
            if length > max(8, self.joystick_radius * 0.3):
                return dx / max(length, self.joystick_radius), dy / max(length, self.joystick_radius)
        return mx, my

    def finger_coords(self, ev):
        """Convert SDL2 normalized finger coords (0..1) to current logical canvas (W,H)."""
        return ev.x * W, ev.y * H

    def on_grimoire_mouse(self, x, y):
        if x < 36 and y < 36:
            self.on_key(pygame.K_ESCAPE)
            return
        if 12 <= y < 42:
            tab = 0 if x < W // 2 else 1
            if tab != self.grimoire_tab:
                self.grimoire_tab = tab
                self.grimoire_i = 0
                self.grimoire_scroll = 0
                self.audio.play("select")
            return
        if y >= 44 and x < 160:
            row = (y - 44) // 24
            kind = "skills" if self.grimoire_tab == 0 else "supers"
            entries = grimoire_entries(self.save, kind)
            index = self.grimoire_scroll + row
            if 0 <= index < len(entries):
                self.grimoire_i = index
                self.audio.play("select")

    def on_mouse_down(self, x, y):
        if self.state == "grimoire":
            self.on_grimoire_mouse(x, y)
        elif self.state == "title":
            menu_top = 70
            menu_bottom = 138
            if menu_top <= y < menu_bottom:
                self.menu_i = min(5, (y - menu_top) * 6 // (menu_bottom - menu_top))
                self.on_key(pygame.K_RETURN)
        elif self.state == "records":
            if (x < 36 and y < 36) or y >= H - 24:
                self.on_key(pygame.K_ESCAPE)
        elif self.state == "settings":
            if (x < 36 and y < 36) or y >= H - 16:
                self.on_key(pygame.K_ESCAPE)
            elif 38 <= y < 163:
                index = min(4, (y - 38) // 25)
                self.settings_i = index
                if index < 2:
                    self.change_setting(index, -1 if x < W // 2 else 1)
                else:
                    self.change_setting(index, confirm=True)
        elif self.state == "modes":
            top = H // 2 - 38
            button_x, button_w, button_h = 36, W - 72, 36
            for i in range(2):
                y0 = top + i * 44
                if button_x <= x < button_x + button_w and y0 <= y < y0 + button_h:
                    self.mode_i = i
                    self.on_key(pygame.K_RETURN)
                    break
            if y >= H - 24:
                self.on_key(pygame.K_ESCAPE)
        elif self.state == "shop":
            if y > H - int(H * 0.16):
                self.on_key(pygame.K_ESCAPE)
            elif y >= int(H * 0.22):
                item_h = max(1, int(H * 0.094))
                start_y = int(H * 0.233)
                self.shop_i = max(0, min(len(META) - 1, (y - start_y) // item_h))
                self.buy_meta(self.shop_i)

    def on_finger_down(self, ev):
        """Mobile controls: drag on the left to move; tap UI to activate it."""
        x, y = self.finger_coords(ev)
        if self.state == "play":
            # Pause button top-right (larger hit area)
            if x > W - 44 and y < 36:
                self.menu_i = 0
                self.set_state("pause")
            # Joystick area: left 60% of screen
            elif x < W * 0.6 and self.touch_id is None:
                self.touch_id = ev.finger_id
                # Fixed joystick position - set on first touch, stays there
                if self.joystick_pos is None:
                    self.joystick_pos = (x, y)
                self.touch_origin = self.joystick_pos
                self.touch_pos = (x, y)
            return
        if self.state == "title":
            menu_top = 70
            menu_bottom = 138
            if menu_top <= y < menu_bottom:
                self.menu_i = min(5, int((y - menu_top) * 6 // (menu_bottom - menu_top)))
                self.on_key(pygame.K_RETURN)
            return
        if self.state == "modes":
            top = H // 2 - 30
            button_x, button_w, button_h = (W - 200) // 2, 200, 28
            for i in range(2):
                y0 = top + i * 36
                if button_x <= x < button_x + button_w and y0 <= y < y0 + button_h:
                    self.mode_i = i
                    self.on_key(pygame.K_RETURN)
                    break
            if y >= H - 24:
                self.on_key(pygame.K_ESCAPE)
            return
        if self.state == "shop":
            # Back button at bottom (proportional)
            if y > H - int(H * 0.16):  # ~28 of 180
                self.on_key(pygame.K_ESCAPE)
            # Shop items start below title area
            elif y >= int(H * 0.22):  # ~40 of 180
                item_h = max(1, int(H * 0.094))  # ~17 of 180
                start_y = int(H * 0.233)  # ~42 of 180
                self.shop_i = max(0, min(len(META) - 1, int((y - start_y) // item_h)))
                self.buy_meta(self.shop_i)
            return
        if self.state in ("records", "settings"):
            self.on_mouse_down(int(x), int(y))
            return
        if self.state == "grimoire":
            if x < 36 and y < 36:
                self.on_key(pygame.K_ESCAPE)
            elif 12 <= y < 42:
                if x < W // 2:
                    self.grimoire_tab = 0
                else:
                    self.grimoire_tab = 1
                self.grimoire_i = 0
                self.grimoire_scroll = 0
                self.audio.play("select")
            elif y >= 44 and x < 160:
                row = (int(y) - 44) // 24
                from ...rooms.role1_onnillou_meta.menu import grimoire_entries
                entries = grimoire_entries(self.save, "skills" if self.grimoire_tab == 0 else "supers")
                index = self.grimoire_scroll + row
                if 0 <= index < len(entries):
                    self.grimoire_i = index
                    self.audio.play("select")
            return
        if self.state == "levelup":
            # Card area: proportional to current logical height
            card_top = int(H * 0.22)   # ~40 of 180
            card_bottom = int(H * 0.81)  # ~145 of 180
            if card_top <= y <= card_bottom and self.choices:
                n = len(self.choices)
                cw, gap = 92, 8
                x0 = (W - (n * cw + (n - 1) * gap)) // 2
                i = int((x - x0) // (cw + gap))
                if 0 <= i < n and x <= x0 + i * (cw + gap) + cw:
                    self.sel = i
                    self.pick_upgrade()
            # Reroll button at bottom
            elif y > H - int(H * 0.11):  # ~20 of 180
                self.on_key(pygame.K_r)
            return
        if self.state == "pause":
            # Pause menu: Continue (top), Settings (middle), Give Up (bottom)
            btn_w, btn_h = W - 60, 28
            btn_x = 30
            # Continue button
            continue_y = int(H * 0.35)
            # Settings button
            settings_y = int(H * 0.5)
            # Give Up button
            give_up_y = int(H * 0.65)
            if btn_x <= x <= btn_x + btn_w:
                if continue_y <= y <= continue_y + btn_h:
                    self.set_state("play")
                    self.audio.play("confirm")
                    return
                elif settings_y <= y <= settings_y + btn_h:
                    self.set_state("settings")
                    self.audio.play("confirm")
                    return
                elif give_up_y <= y <= give_up_y + btn_h:
                    self.on_key(pygame.K_g)
                    return
            # Tap outside buttons = resume
            self.set_state("play")
            return
        if self.state == "settings":
            # Settings sliders, toggles, and back button
            # Handle slider drag
            if self.touch_id is not None:
                return
            # Back button at bottom
            back_y = H - 30
            if y > back_y:
                self.save_settings()
                self.set_state("pause")
                self.audio.play("confirm")
                return
            # Volume sliders (3 sliders)
            slider_y_start = int(H * 0.15)
            slider_h = 20
            for i, key in enumerate(["master_volume", "music_volume", "sfx_volume"]):
                sy = slider_y_start + i * (slider_h + 14)
                slider_x = 40
                slider_w = W - 80
                if slider_x <= x <= slider_x + slider_w and sy <= y <= sy + slider_h:
                    self.settings[key] = clamp((x - slider_x) / slider_w, 0.0, 1.0)
                    self.apply_settings()
                    return
            # Joystick size slider
            joy_sy = slider_y_start + 3 * (slider_h + 14)
            if 40 <= x <= W - 40 and joy_sy <= y <= joy_sy + slider_h:
                self.settings["joystick_size"] = int(16 + clamp((x - 40) / (W - 80), 0.0, 1.0) * 32)
                self.joystick_radius = self.settings["joystick_size"]
                return
            # Toggles
            toggle_y = slider_y_start + 4 * (slider_h + 14)
            tb_x = 40
            tb_w = 60
            # Show FPS toggle
            if tb_x <= x <= tb_x + tb_w and toggle_y <= y <= toggle_y + slider_h:
                self.settings["show_fps"] = not self.settings.get("show_fps", False)
                return
            # Low FX toggle
            low_y = toggle_y + slider_h + 14
            if tb_x <= x <= tb_x + tb_w and low_y <= y <= low_y + slider_h:
                self.settings["low_fx"] = not self.settings.get("low_fx", True)
                self.apply_settings()  # Re-apply to update max_parts/max_texts
                return
            return
        if self.state in ("gameover", "victory") and self.state_t > 0.8:
            if (self.state == "victory" and self.mode == "standard" and
                    self.result.get("won") and H - 34 <= y < H - 20):
                self.on_key(pygame.K_c)
                return
            # Lower half = retry, upper half = menu
            self.on_key(pygame.K_RETURN if y > H * 0.65 else pygame.K_ESCAPE)

    def on_key(self, key):
        if key == pygame.K_m:
            self.audio.toggle_mute()
            return
        if key == pygame.K_F11:
            pygame.display.toggle_fullscreen()
            return
        confirm = key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER)
        up = key in (pygame.K_UP, pygame.K_w)
        down = key in (pygame.K_DOWN, pygame.K_s)
        left = key in (pygame.K_LEFT, pygame.K_a)
        right = key in (pygame.K_RIGHT, pygame.K_d)
        back = key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)
        st = self.state
        if st == "title":
            if up or down:
                self.menu_i = (self.menu_i + (1 if down else -1)) % 6
                self.audio.play("select")
            elif confirm:
                self.audio.play("confirm")
                if self.menu_i == 0:
                    self.mode_i = 0
                    self.set_state("modes")
                elif self.menu_i == 1:
                    self.set_state("shop")
                elif self.menu_i == 2:
                    self.grimoire_tab = 0
                    self.grimoire_i = 0
                    self.grimoire_scroll = 0
                    self.set_state("grimoire")
                elif self.menu_i == 3:
                    self.set_state("records")
                elif self.menu_i == 4:
                    self.settings_i = 0
                    self.set_state("settings")
                else:
                    self.quit()
        elif st == "modes":
            if up or down or left or right:
                self.mode_i = (self.mode_i + (1 if down or right else -1)) % 2
                self.audio.play("select")
            elif confirm:
                if self.mode_i == 0:
                    self.audio.play("confirm")
                    self.new_run(start=True, mode="standard")
                elif self.start_mode("infinity"):
                    self.audio.play("confirm")
                else:
                    self.audio.play("deny")
            elif back:
                self.set_state("title")
        elif st == "shop":
            if up or down:
                self.shop_i = (self.shop_i + (1 if down else -1)) % len(META)
                self.audio.play("select")
            elif confirm:
                self.buy_meta(self.shop_i)
            elif back:
                self.set_state("title")
        elif st == "grimoire":
            if left or right:
                self.grimoire_tab = 1 - self.grimoire_tab
                self.grimoire_i = 0
                self.grimoire_scroll = 0
                self.audio.play("select")
            elif up:
                kind = "skills" if self.grimoire_tab == 0 else "supers"
                entries = grimoire_entries(self.save, kind)
                if entries:
                    self.grimoire_i = (self.grimoire_i - 1) % len(entries)
                    self.audio.play("select")
            elif down:
                kind = "skills" if self.grimoire_tab == 0 else "supers"
                entries = grimoire_entries(self.save, kind)
                if entries:
                    self.grimoire_i = (self.grimoire_i + 1) % len(entries)
                    self.audio.play("select")
            elif confirm:
                self.audio.play("confirm")
            elif back:
                self.set_state("title")
        elif st == "records":
            if back or confirm:
                self.set_state("title")
        elif st == "settings":
            if up or down:
                self.settings_i = (self.settings_i + (1 if down else -1)) % 5
                self.audio.play("select")
            elif left:
                self.change_setting(self.settings_i, -1)
            elif right:
                self.change_setting(self.settings_i, 1)
            elif confirm:
                self.change_setting(self.settings_i, confirm=True)
            elif back:
                self.set_state("title")
        elif st == "play":
            if back or key == pygame.K_p:
                self.menu_i = 0
                self.set_state("pause")
        elif st == "pause":
            if key == pygame.K_p or back or confirm:
                self.audio.play("confirm")
                self.set_state("play")
            elif key in (pygame.K_g, pygame.K_q):
                self.p.hp = 0
                self.set_state("play")
                self.player_down(force=True)
        elif st == "levelup":
            if left or key == pygame.K_UP:
                self.sel = (self.sel - 1) % len(self.choices)
                self.audio.play("select")
            elif right or key == pygame.K_DOWN:
                self.sel = (self.sel + 1) % len(self.choices)
                self.audio.play("select")
            elif key in (pygame.K_1, pygame.K_2, pygame.K_3):
                idx = key - pygame.K_1
                if idx < len(self.choices):
                    self.sel = idx
                    self.pick_upgrade()
            elif confirm:
                self.pick_upgrade()
            elif key == pygame.K_r:
                if self.p.rerolls > 0:
                    self.p.rerolls -= 1
                    self.choices = self.roll_choices()
                    self.sel = 0
                    self.audio.play("confirm")
                else:
                    self.audio.play("deny")
        elif st == "settings":
            # Settings keyboard navigation
            if back:
                self.save_settings()
                self.set_state("pause")
                self.audio.play("confirm")
        elif st in ("gameover", "victory"):
            if self.state_t > 0.8:
                if key == pygame.K_c and st == "victory" and self.mode == "standard" and self.result.get("won"):
                    if self.continue_infinity():
                        self.audio.play("confirm")
                elif confirm:
                    self.audio.play("confirm")
                    self.new_run(start=True)
                elif back:
                    self.audio.music("calm")
                    self.set_state("title")


def main():
    # Import lazily to avoid the package facade importing this module while it
    # is still being initialized.
    from ... import Game
    Game().run()

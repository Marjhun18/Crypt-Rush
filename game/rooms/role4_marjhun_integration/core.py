import copy

from ...shared import *
from ...entities import *
from ...art import Art
from ...audio import Audio
from ...pause_menu import MenuKit
from ...rooms.role1_onnillou_meta.content import META
from ...rooms.role1_onnillou_meta.menu import grimoire_entries
from ...rooms.role1_onnillou_meta.save import DEFAULT_SAVE, record_run


class CoreMixin:
    def __init__(self):
        # Detect mobile BEFORE pygame.init() so we can set proper flags
        self.is_mobile = (sys.platform == "android" or
                          bool(os.environ.get("ANDROID_APP_PATH") or os.environ.get("ANDROID_ARGUMENT")))
        # Keep mobile runs landscape-first. Android's manifest uses
        # sensorLandscape, while desktop continues to adapt to any aspect.
        if self.is_mobile:
            os.environ.setdefault("SDL_ORIENTATIONS", "LandscapeLeft LandscapeRight")
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("CRYPT RUSH")
        # Fullscreen on Android, resizable window on desktop
        flags = pygame.FULLSCREEN | pygame.SCALED if self.is_mobile else pygame.RESIZABLE | pygame.SCALED
        self.display_flags = flags
        # SCALED maps this low-resolution logical surface to the device display.
        # Starting at the game's 320x180 canvas avoids rendering Android at the
        # doubled SCALE resolution and then scaling that full frame again.
        initial_size = (W, H) if self.is_mobile else (W * SCALE, H * SCALE)
        self.window = pygame.display.set_mode(initial_size, flags)
        self.canvas = pygame.Surface((W, H))
        self._title_veil = pygame.Surface((W, H))
        self._title_veil.fill(BLACK)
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
        # Settings (must be before apply_settings)
        self.settings = {
            "master_volume": self.save["settings"].get("master_volume", 0.7),
            "music_volume": self.save["settings"].get("music_volume", 0.34),
            "sfx_volume": self.save["settings"].get("sfx_volume", 1.0),
            "joystick_size": self.save["settings"].get("joystick_size", 28),
            "show_fps": self.save["settings"].get("show_fps", False),
            "low_fx": self.save["settings"].get("low_fx", True),
            "screen_shake": self.save["settings"].get("screen_shake", True),
            "flash": self.save["settings"].get("flash", True),
        }
        self.load_settings()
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
        self.result_hover = -1
        self.result_focus = 0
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
        self.menu_touch_id = None
        self.menu_touch_origin = None
        self.menu_touch_pos = None
        self.menu_touch_scroll_y = None
        self.menu_touch_scroll_accum = 0
        self.joystick_pos = None  # Fixed joystick position (set on first drag)
        self.joystick_radius = 28  # Larger joystick
        self.title_bats = [[random.uniform(0, W), random.uniform(20, H - 20), random.uniform(20, 50),
                            random.uniform(0, 6.28)] for _ in range(7)]
        self.p = None
        self.result = {}
        self.choices, self.sel = [], 0
        self.levelup_free_rerolls = 0
        # --- MenuKit integration ---
        self.kit = MenuKit(
            W, H, draw_text,
            get_setting=self._get_setting,
            set_setting=self._set_setting,
            reset_settings=self._reset_settings,
            save=lambda: write_save(self.save),
            preview_sfx=lambda: self.audio.play("confirm"),
            click_sfx=lambda: self.audio.play("select"),
            transform=self._pointer_to_canvas,
            use_finger_events=True
        )
        self.kit.on_pause_request = self.open_pause
        self.new_run(start=False)

    def _pointer_to_canvas(self, pos):
        """Map SDL/window mouse coordinates into the current logical canvas."""
        window_w, window_h = self.window.get_size()
        return (int(pos[0] * self.canvas.get_width() / max(1, window_w)),
                int(pos[1] * self.canvas.get_height() / max(1, window_h)))

    def _get_setting(self, key):
        value = self.settings[key]
        if key == "joystick_size":
            return (value - 16) / 32.0
        return value

    def _set_setting(self, key, value):
        if key == "joystick_size":
            value = int(round(16 + clamp(value, 0.0, 1.0) * 32))
            self.joystick_radius = value
        elif key in ("show_fps", "low_fx", "screen_shake", "flash"):
            value = bool(value)
        else:
            value = clamp(value, 0.0, 1.0)
        self.settings[key] = value
        self.save["settings"][key] = value
        if key in ("master_volume", "music_volume", "sfx_volume", "low_fx"):
            self.apply_settings()

    def _reset_settings(self):
        defaults = DEFAULT_SAVE["settings"]
        self.settings.update(copy.deepcopy(defaults))
        self.apply_settings()
        self.save.setdefault("settings", {}).update(copy.deepcopy(defaults))
        write_save(self.save)

    def load_settings(self):
        s = self.save.get("settings")
        if isinstance(s, dict):
            for k, v in s.items():
                if k in self.settings:
                    self.settings[k] = v
            self.joystick_radius = self.settings.get("joystick_size", 28)

    def save_settings(self):
        self.save.setdefault("settings", {}).update(self.settings)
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
        # Keep a dense but bounded mobile crowd; desktop retains the full cap.
        self.max_enemies = 110 if self.is_mobile and self.settings.get("low_fx", True) else MAX_ENEMIES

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
        self._title_veil = pygame.Surface((new_w, new_h))
        self._title_veil.fill(BLACK)
        if hasattr(self, "kit"):
            self.kit.resize(new_w, new_h)
        if hasattr(self, "art"):
            self.art.resize(new_w, new_h)
        if self.p is not None:
            self.p.x += (new_w - old_w) / 2
            self.p.y += (new_h - old_h) / 2

    def present(self):
        # Android's SCALED surface reports its virtual size; use the physical
        # window size only to choose a low-resolution canvas with the same
        # aspect ratio. Recreate the logical display surface only on rotation
        # or resize, not every frame.
        if self.is_mobile:
            ww, wh = pygame.display.get_window_size()
        else:
            ww, wh = self.window.get_size()
        self.resize_playfield(ww, wh)
        if self.is_mobile and self.window.get_size() != self.canvas.get_size():
            self.window = pygame.display.set_mode(self.canvas.get_size(), self.display_flags)
        if self.canvas.get_size() == self.window.get_size():
            self.window.blit(self.canvas, (0, 0))
        else:
            # Supply the display surface as the destination to avoid allocating
            # a full-screen temporary Surface on every frame (notably costly on
            # Android's software-rendered SDL path).
            pygame.transform.scale(self.canvas, self.window.get_size(), self.window)
        pygame.display.flip()

    def set_state(self, name):
        self.state = name
        self.state_t = 0.0
        self.kit.hud_enabled = name == "play"
        self.kit._hud_down = False
        self.kit._hud_hover = False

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
            # Android's SDL may synthesize mouse events alongside raw finger
            # input. Prefer one input path there to prevent duplicate menu
            # activations and hover/swipe crashes; PC mouse remains unchanged.
            if self.is_mobile and ev.type in (
                    pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP,
                    pygame.MOUSEMOTION, pygame.MOUSEWHEEL):
                continue
            # Modal overlays own all menu input, including keys they do not
            # recognize, so controls beneath them can never activate.
            if self.kit.active and ev.type in (
                    pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP,
                    pygame.MOUSEMOTION, pygame.FINGERDOWN, pygame.FINGERUP,
                    pygame.FINGERMOTION):
                self.kit.handle_event(ev)
                continue
            elif ev.type == pygame.KEYDOWN:
                self.on_key(ev.key)
                # Do not pass this key to MenuKit again: ESC may just have
                # opened the pause overlay, where the same ESC would resume it.
                continue
            elif ev.type == pygame.MOUSEWHEEL and self.state == "grimoire":
                window_w, window_h = self.window.get_size()
                mx, my = pygame.mouse.get_pos()
                mx = mx * W // max(1, window_w)
                my = my * H // max(1, window_h)
                if 44 <= my < H - 16 and mx < 164:
                    self.scroll_grimoire(-1 if ev.y > 0 else 1)
                continue
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                window_w, window_h = self.window.get_size()
                mx = ev.pos[0] * W // max(1, window_w)
                my = ev.pos[1] * H // max(1, window_h)
                self.on_mouse_down(mx, my)
            elif ev.type == pygame.MOUSEMOTION and not self.kit.active:
                window_w, window_h = self.window.get_size()
                mx = ev.pos[0] * W // max(1, window_w)
                my = ev.pos[1] * H // max(1, window_h)
                if self.state == "title" and 70 <= my < 138:
                    self.menu_i = min(5, (my - 70) * 6 // 68)
                elif self.state == "modes":
                    top = H // 2 - 30
                    if (W - 200) // 2 <= mx < (W + 200) // 2:
                        for i in range(2):
                            y0 = top + i * 36
                            if y0 <= my < y0 + 28:
                                self.mode_i = i
                                break
                elif self.state in ("gameover", "victory"):
                    self.result_hover = next((i for i, (rect, _label, _action) in
                                              enumerate(self.result_action_layout())
                                              if rect.inflate(10, 8).collidepoint(mx, my)), -1)
                    if self.result_hover >= 0:
                        self.result_focus = self.result_hover
                elif self.state in ("levelup", "boss_reward"):
                    choice = self._upgrade_card_at(mx, my)
                    if choice is not None:
                        self.sel = choice
                elif self.state == "shop" and my >= int(H * 0.22):
                    item_h = max(1, int(H * 0.094))
                    start_y = int(H * 0.233)
                    index = (my - start_y) // item_h
                    if 0 <= index < len(META):
                        self.shop_i = index
                elif self.state == "grimoire":
                    if 12 <= my < 42:
                        self.grimoire_tab = 0 if mx < W // 2 else 1
                    elif my >= 44 and mx < 160:
                        entries = grimoire_entries(
                            self.save, "skills" if self.grimoire_tab == 0 else "supers")
                        index = self.grimoire_scroll + (my - 44) // 24
                        if index < len(entries):
                            self.grimoire_i = index
            elif ev.type == pygame.FINGERDOWN:
                x, y = self.finger_coords(ev)
                if (self.state == "play" and self.kit.hud_enabled
                        and self.kit.hud_rect.collidepoint(x, y)):
                    self.kit.click_sound()
                    self.open_pause()
                    continue
                if self.state == "play":
                    self.on_finger_down(ev)
                else:
                    # Do not activate a menu on touch-down: a swipe that starts
                    # across a menu row is a gesture, not a tap. This also avoids
                    # click-through when SDL emits both finger and mouse events.
                    self.menu_touch_id = ev.finger_id
                    self.menu_touch_origin = self.menu_touch_pos = (x, y)
                    self.menu_touch_scroll_y = y if (
                        self.state == "grimoire" and 44 <= y < H - 16 and x < 164
                    ) else None
                    self.menu_touch_scroll_accum = 0
                continue
            elif ev.type == pygame.FINGERMOTION:
                if ev.finger_id == self.touch_id:
                    self.touch_pos = self.finger_coords(ev)
                elif ev.finger_id == self.menu_touch_id:
                    self.menu_touch_pos = self.finger_coords(ev)
                    x, y = self.menu_touch_pos
                    if self.menu_touch_scroll_y is not None:
                        if 44 <= y < H - 16 and x < 164:
                            self.menu_touch_scroll_accum += self.menu_touch_scroll_y - y
                            self.menu_touch_scroll_y = y
                            rows = int(self.menu_touch_scroll_accum / 24)
                            if rows:
                                self.scroll_grimoire(rows)
                                self.menu_touch_scroll_accum -= rows * 24
                        else:
                            # Keep the gesture a scroll if the finger briefly
                            # crosses the list edge; re-entering won't tap a row.
                            self.menu_touch_scroll_y = y
                continue
            elif ev.type == pygame.FINGERUP:
                if ev.finger_id == self.touch_id:
                    self.touch_id = self.touch_origin = self.touch_pos = None
                    self.joystick_pos = None
                elif ev.finger_id == self.menu_touch_id:
                    end = self.finger_coords(ev)
                    start = self.menu_touch_origin
                    was_scroll = self.menu_touch_scroll_y is not None and (
                        self.menu_touch_pos is not None and start is not None and
                        abs(self.menu_touch_pos[1] - start[1]) > 8
                    )
                    self.menu_touch_id = self.menu_touch_origin = self.menu_touch_pos = None
                    self.menu_touch_scroll_y = None
                    self.menu_touch_scroll_accum = 0
                    if (not was_scroll and start and
                            math.hypot(end[0] - start[0], end[1] - start[1]) <= 8):
                        self.on_finger_tap(*end)
                continue
            elif ev.type == pygame.WINDOWFOCUSLOST and self.state == "play":
                self.open_pause()

            # With no modal screen, allow MenuKit to handle HUD button events.
            if self.kit.handle_event(ev):
                continue  # event consumed by menus

        if self.state == "play":
            self.update_play(dt)
        self.kit.update(dt)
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
        if x < 48 and y >= H - 24:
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

    def scroll_grimoire(self, direction):
        kind = "skills" if self.grimoire_tab == 0 else "supers"
        entries = grimoire_entries(self.save, kind)
        max_scroll = max(0, len(entries) - 5)
        next_scroll = max(0, min(max_scroll, self.grimoire_scroll + int(direction)))
        if next_scroll != self.grimoire_scroll:
            self.grimoire_scroll = next_scroll
            self.grimoire_i = max(self.grimoire_scroll,
                                  min(self.grimoire_i, self.grimoire_scroll + 4))
            self.audio.play("select")

    def menu_back_rect(self):
        """Large-enough, consistent back target for browsable game menus."""
        # Keep its lower edge clear of the Grimoire's tab row at y=18.
        return pygame.Rect(4, 1, min(46, max(36, W // 5)), 16)

    def on_mouse_down(self, x, y):
        if self.state in ("modes", "shop", "grimoire", "records") and self.menu_back_rect().collidepoint(x, y):
            self.on_key(pygame.K_ESCAPE)
            return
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
        elif self.state in ("gameover", "victory") and self.state_t > 0.8:
            self._activate_result_at(x, y)
        elif self.state == "modes":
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
        elif self.state == "shop":
            if y > H - int(H * 0.16):
                self.on_key(pygame.K_ESCAPE)
            elif y >= int(H * 0.22):
                item_h = max(1, int(H * 0.094))
                start_y = int(H * 0.233)
                self.shop_i = max(0, min(len(META) - 1, (y - start_y) // item_h))
                self.buy_meta(self.shop_i)
        elif self.state in ("levelup", "boss_reward"):
            if self.state == "boss_reward" and self._boss_reward_page_click(x, y):
                return
            choice = self._upgrade_card_at(x, y)
            if choice is not None:
                self.sel = choice
                self.pick_upgrade()
            elif self.state == "levelup" and y >= H - 20:
                self.reroll_levelup()

    def _upgrade_card_at(self, x, y):
        if not self.choices:
            return None
        if self.state == "boss_reward":
            page_size = 3
            page = self.sel // page_size
            start = page * page_size
            visible = self.choices[start:start + page_size]
            cw, ch, gap = min(82, (W - 48) // 3), 72, 5
            total = len(visible) * cw + max(0, len(visible) - 1) * gap
            x0 = (W - total) // 2
            top = max(48, (H - ch) // 2 - 2)
            for local_i in range(len(visible)):
                rect = pygame.Rect(x0 + local_i * (cw + gap), top, cw, ch)
                if rect.collidepoint(x, y):
                    return start + local_i
            return None
        n = len(self.choices)
        cw, ch, gap = 92, 88, 8
        x0 = (W - (n * cw + (n - 1) * gap)) // 2
        for i in range(n):
            if pygame.Rect(x0 + i * (cw + gap), 40, cw, ch).collidepoint(x, y):
                return i
        return None

    def _boss_reward_page_click(self, x, y):
        if self.state != "boss_reward" or not self.choices:
            return False
        card_y = max(48, (H - 72) // 2 - 2)
        if y < card_y or y >= card_y + 72:
            return False
        current = self.sel // 3
        pages = (len(self.choices) + 2) // 3
        if x < 24 and current > 0:
            self.sel = (current - 1) * 3
            return True
        if x >= W - 24 and current + 1 < pages:
            self.sel = (current + 1) * 3
            return True
        return False

    def on_finger_down(self, ev):
        """Mobile controls: drag on the left to move; tap UI to activate it."""
        x, y = self.finger_coords(ev)
        if self.state == "play":
            if self.kit.hud_enabled and self.kit.hud_rect.collidepoint(x, y):
                self.kit.click_sound()
                self.open_pause()
                return
            # Joystick area: left 60% of screen
            elif x < W * 0.6 and self.touch_id is None:
                self.touch_id = ev.finger_id
                # Floating thumbstick: anchor at the current left-thumb press.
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
        if self.state in ("gameover", "victory"):
            if self.state_t > 0.8:
                self._activate_result_at(x, y)
            return
        if self.state == "modes":
            if self.menu_back_rect().collidepoint(x, y):
                self.on_key(pygame.K_ESCAPE)
                return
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
            if self.menu_back_rect().collidepoint(x, y):
                self.on_key(pygame.K_ESCAPE)
                return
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
        if self.state in ("records",):
            if self.menu_back_rect().collidepoint(x, y):
                self.on_key(pygame.K_ESCAPE)
                return
            self.on_mouse_down(int(x), int(y))
            return
        if self.state == "grimoire":
            if self.menu_back_rect().collidepoint(x, y):
                self.on_key(pygame.K_ESCAPE)
                return
            if x < 48 and y >= H - 24:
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
        if self.state in ("levelup", "boss_reward"):
            if self.state == "boss_reward" and self._boss_reward_page_click(x, y):
                return
            choice = self._upgrade_card_at(int(x), int(y))
            if choice is not None:
                self.sel = choice
                self.pick_upgrade()
            elif self.state == "levelup" and y > H - int(H * 0.11):
                self.reroll_levelup()
            return

    def on_finger_tap(self, x, y):
        """Dispatch a confirmed, low-motion touch as one logical click."""
        if self.state == "title":
            if 70 <= y < 138:
                self.menu_i = min(5, int((y - 70) * 6 // 68))
                self.on_key(pygame.K_RETURN)
        elif self.state in ("modes", "shop", "grimoire", "records",
                            "levelup", "boss_reward", "gameover", "victory"):
            self.on_finger_down(type("Tap", (), {"x": x / max(1, W),
                                                   "y": y / max(1, H),
                                                   "finger_id": -1})())

    def open_pause(self):
        if self.state != "play":
            return
        self.set_state("pause")
        self.kit.open_pause(
            get_stats=lambda: dict(time=self.time, kills=self.kills, level=self.p.level,
                                  gold=self.kills // 4 + int(self.time / 6)),
            on_continue=self.resume_play,
            on_give_up=self.give_up
        )

    def reroll_levelup(self):
        """Reroll normal XP cards; evolution and boss rewards are deliberate."""
        if (self.state != "levelup" or not self.choices or
                self.choices[0].get("kind") == "evolution"):
            self.audio.play("deny")
            return False
        if self.levelup_free_rerolls > 0:
            self.levelup_free_rerolls -= 1
        elif self.p.rerolls > 0:
            self.p.rerolls -= 1
        else:
            self.audio.play("deny")
            return False
        self.choices = self.roll_choices()
        self.sel = 0
        self.audio.play("confirm")
        return True

    def result_action_layout(self):
        """Return compact, touch-friendly action buttons for a completed run."""
        if self.result.get("won") and self.result.get("mode") == "standard":
            actions = (("CONTINUE INFINITY", "infinity"), ("EXIT", "exit"))
        else:
            actions = (("START AGAIN", "again"), ("EXIT", "exit"))
        gap = 12
        bw = min(108, (W - 32 - gap) // 2)
        total = bw * 2 + gap
        x0 = (W - total) // 2
        y = H - 21
        return [(pygame.Rect(x0 + i * (bw + gap), y, bw, 14), label, action)
                for i, (label, action) in enumerate(actions)]

    def _activate_result_at(self, x, y):
        for index, (rect, _label, action) in enumerate(self.result_action_layout()):
            if rect.inflate(10, 8).collidepoint(x, y):
                self.result_focus = index
                self.audio.play("confirm")
                if action == "infinity":
                    self.continue_infinity()
                elif action == "again":
                    self.new_run(start=True)
                else:
                    self.audio.music("calm")
                    self.set_state("title")
                return True
        return False

    def resume_play(self):
        self.set_state("play")

    def give_up(self):
        self.set_state("play")
        self.p.hp = 0
        self.player_down(force=True)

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
                    self.kit.open_settings()
                else:
                    self.quit()
        elif st == "modes":
            if up or down or left or right:
                self.mode_i = (self.menu_i + (1 if down or right else -1)) % 2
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
        elif st == "play":
            if back or key == pygame.K_p:
                self.open_pause()
        elif st in ("levelup", "boss_reward"):
            if left or key == pygame.K_UP:
                self.sel = (self.sel - 1) % len(self.choices)
                self.audio.play("select")
            elif right or key == pygame.K_DOWN:
                self.sel = (self.sel + 1) % len(self.choices)
                self.audio.play("select")
            elif key in (pygame.K_1, pygame.K_2, pygame.K_3):
                idx = key - pygame.K_1
                if st == "boss_reward":
                    idx += (self.sel // 3) * 3
                if idx < len(self.choices):
                    self.sel = idx
                    self.pick_upgrade()
            elif confirm:
                self.pick_upgrade()
            elif key == pygame.K_r and st == "levelup":
                self.reroll_levelup()
        elif st in ("gameover", "victory"):
            if self.state_t > 0.8:
                if key == pygame.K_c and st == "victory" and self.mode == "standard" and self.result.get("won"):
                    if self.continue_infinity():
                        self.audio.play("confirm")
                elif left or right or up or down:
                    count = len(self.result_action_layout())
                    step = 1 if right or down else -1
                    self.result_focus = (self.result_focus + step) % max(1, count)
                    self.audio.play("select")
                elif confirm:
                    actions = self.result_action_layout()
                    if actions:
                        rect, _label, action = actions[self.result_focus % len(actions)]
                        self._activate_result_at(rect.centerx, rect.centery)
                elif back:
                    self.audio.music("calm")
                    self.set_state("title")


def main():
    # Import lazily to avoid the package facade importing this module while it
    # is still being initialized.
    from ... import Game
    Game().run()

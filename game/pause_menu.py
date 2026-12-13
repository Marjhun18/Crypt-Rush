"""
pause_menu.py  -  Pause menu, Settings screen and Give-Up confirmation for CRYPT RUSH.

Self-contained: needs only pygame and the game's own `draw_text` function
    draw_text(surf, text, x, y, color, scale, align, shadow)      (3x5 pixel font, align "l" | "c" | "r")

All coordinates are LOGICAL pixels (default 320x180). Nothing here knows about the rest of the game.
The game talks to it through callbacks (see MenuKit.__init__) and four calls:

    kit.handle_event(ev) -> bool     # call first for every pygame event; True = consumed
    kit.update(dt)                   # every frame
    kit.draw(surf)                   # every frame, AFTER the game world/title is drawn
    kit.open_pause(...) / kit.open_settings()

Navigation uses a STACK of screens, so "BACK" always returns to the screen you came from:
    pause -> settings -> BACK  => pause          title -> settings -> BACK  => title (stack empty)
"""
import pygame

BLACK = (16, 14, 28)
WHITE = (244, 244, 240)
GRAY = (150, 150, 170)
DGRAY = (66, 64, 92)
RED = (224, 64, 72)
GREEN = (80, 200, 100)
YELLOW = (252, 226, 96)
CYAN = (80, 220, 240)
PANEL = (30, 26, 52)
PANEL_EDGE = (96, 86, 150)

UP_KEYS = (pygame.K_UP, pygame.K_w)
DOWN_KEYS = (pygame.K_DOWN, pygame.K_s)
LEFT_KEYS = (pygame.K_LEFT, pygame.K_a)
RIGHT_KEYS = (pygame.K_RIGHT, pygame.K_d)
OK_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
BACK_KEYS = (pygame.K_ESCAPE, pygame.K_BACKSPACE, getattr(pygame, "K_AC_BACK", -999))


def text_width(s, scale=1):
    """Width in px of the 3x5 font (no shadow)."""
    return len(str(s)) * 4 * scale - scale


def fmt_time(t):
    t = int(t)
    return "%02d:%02d" % (t // 60, t % 60)


def draw_panel(surf, rect, fill=PANEL, edge=PANEL_EDGE, opacity=255):
    outer = rect.inflate(4, 4)
    layer = pygame.Surface(outer.size, pygame.SRCALPHA)
    local = rect.move(-outer.x, -outer.y)
    pygame.draw.rect(layer, BLACK, local.inflate(4, 4))
    pygame.draw.rect(layer, edge, local.inflate(2, 2))
    pygame.draw.rect(layer, fill, local)
    layer.set_alpha(max(0, min(255, int(opacity))))
    surf.blit(layer, outer.topleft)


# ----------------------------------------------------------------------------
# Widgets
# ----------------------------------------------------------------------------
class Button:
    STYLES = {
        "normal": dict(fill=(48, 42, 86), edge=(120, 110, 180), hi=(72, 64, 124)),
        "primary": dict(fill=(30, 92, 62), edge=(96, 220, 130), hi=(48, 126, 86)),
        "danger": dict(fill=(116, 30, 42), edge=(236, 84, 96), hi=(152, 46, 60)),
    }

    def __init__(self, rect, label, on_press, style="normal", scale=1, opacity=255,
                 subtle=False):
        self.rect = pygame.Rect(rect)
        self.label, self.on_press, self.style, self.scale = label, on_press, style, scale
        self.opacity = max(0, min(255, int(opacity)))
        self.subtle = bool(subtle)

    def hit(self, x, y):
        return self.rect.collidepoint(x, y)

    def activate(self):
        if self.on_press:
            self.on_press()

    def draw(self, surf, text, focused, pressed):
        st = self.STYLES[self.style]
        r = self.rect
        pad = (2 if self.subtle else 4) if focused else 1
        layer = pygame.Surface((r.w + pad * 2, r.h + pad * 2), pygame.SRCALPHA)
        lr = r.move(pad - r.x, pad - r.y)
        pygame.draw.rect(layer, BLACK, lr.inflate(2, 2))
        edge = tuple(min(255, c + (16 if self.subtle else 35)) for c in st["edge"]) if focused else st["edge"]
        base_fill = tuple(min(255, c + (8 if self.subtle else 18)) for c in st["fill"]) if focused else st["fill"]
        fill = tuple(int(c * 0.7) for c in base_fill) if pressed else base_fill
        pygame.draw.rect(layer, edge, lr)
        pygame.draw.rect(layer, fill, lr.inflate(-2, -2))
        if not pressed:
            pygame.draw.line(layer, st["hi"], (lr.x + 1, lr.y + 1), (lr.right - 2, lr.y + 1))
        if focused and not self.subtle:
            pygame.draw.rect(layer, WHITE, lr.inflate(2, 2), 1)
        elif focused:
            pygame.draw.line(layer, YELLOW, (lr.x + 2, lr.y + 2),
                             (lr.x + 2, lr.bottom - 3), 2)
        layer.set_alpha(self.opacity)
        surf.blit(layer, (r.x - pad, r.y - pad))
        # text is centred on the BUTTON rect (the font is 5 px tall; shadow adds 1 px, so use (h - 6) // 2)
        ty = r.y + (r.h - 5 * self.scale - 1) // 2 + (1 if pressed else 0)
        text(surf, self.label, r.centerx, ty, WHITE, self.scale, "c")


class Toggle(Button):
    def __init__(self, rect, label, get, set_, on_commit):
        super().__init__(rect, label, None, "normal", 1)
        self.base_label = label
        self.get, self.set, self.on_commit = get, set_, on_commit

    def activate(self):
        self.set(not bool(self.get()))
        if self.on_commit:
            self.on_commit()

    def draw(self, surf, text, focused, pressed):
        self.label = "%s %s" % (self.base_label, "ON" if self.get() else "OFF")
        super().draw(surf, text, focused, pressed)


class Slider:
    """Horizontal 0..1 slider. Value changes are applied LIVE; `on_commit` fires on release / key press."""

    def __init__(self, rect, label, get, set_, on_commit=None):
        self.rect = pygame.Rect(rect)          # whole row: label line + track
        self.label, self.get, self.set, self.on_commit = label, get, set_, on_commit
        self.dragging = False

    @property
    def track(self):
        return pygame.Rect(self.rect.x, self.rect.y + 8, self.rect.w, 6)

    def hit(self, x, y):
        return self.rect.inflate(12, 4).collidepoint(x, y)

    def _set_from_x(self, x):
        t = self.track
        v = (x - t.x) / float(t.w)
        v = round(max(0.0, min(1.0, v)) * 20) / 20.0      # snap to 5 %
        self.set(v)

    def down(self, x, y):
        self.dragging = True
        self._set_from_x(x)

    def move(self, x, y):
        if self.dragging:
            self._set_from_x(x)

    def up(self):
        if self.dragging:
            self.dragging = False
            if self.on_commit:
                self.on_commit()

    def nudge(self, direction):
        v = round((self.get() + direction * 0.1) * 10) / 10.0
        self.set(max(0.0, min(1.0, v)))
        if self.on_commit:
            self.on_commit()

    def draw(self, surf, text, focused):
        r, t, v = self.rect, self.track, self.get()
        accent = (58, 156, 174) if focused else GRAY
        text(surf, self.label, r.x, r.y, WHITE if focused else GRAY, 1)
        text(surf, "%d%%" % int(round(v * 100)), r.right, r.y, YELLOW, 1, "r")
        pygame.draw.rect(surf, BLACK, t.inflate(2, 2))
        pygame.draw.rect(surf, (82, 76, 126) if focused else DGRAY, t)
        fw = int(t.w * v)
        if fw > 0:
            pygame.draw.rect(surf, accent, (t.x, t.y, fw, t.h))
            pygame.draw.rect(surf, (150, 203, 210) if focused else WHITE,
                             (t.x, t.y, fw, 1))
        kx = max(t.x + 2, min(t.right - 3, t.x + fw))
        knob = pygame.Rect(kx - 3, t.centery - 6, 6, 12)
        pygame.draw.rect(surf, BLACK, knob.inflate(2, 2))
        pygame.draw.rect(surf, (194, 195, 211) if (focused or self.dragging)
                         else (164, 164, 182), knob)
        if focused or self.dragging:
            pygame.draw.rect(surf, accent, knob.inflate(4, 4), 1)


# ----------------------------------------------------------------------------
# Screens
# ----------------------------------------------------------------------------
class Screen:
    def __init__(self, kit):
        self.kit = kit
        self.widgets = []
        self.focus = 0
        self.pressed = None

    # navigation -------------------------------------------------------------
    def back(self):
        self.kit.pop()

    def key(self, key):
        """Returns True when the key was used."""
        n = len(self.widgets)
        if key in UP_KEYS and n:
            self.focus = (self.focus - 1) % n
            return True
        if key in DOWN_KEYS and n:
            self.focus = (self.focus + 1) % n
            return True
        if key in LEFT_KEYS or key in RIGHT_KEYS:
            w = self.widgets[self.focus] if n else None
            if isinstance(w, Slider):
                w.nudge(-1 if key in LEFT_KEYS else 1)
            return True
        if key in OK_KEYS:
            w = self.widgets[self.focus] if n else None
            if isinstance(w, Button):
                self.kit.click_sound()
                w.activate()
            return True
        if key in BACK_KEYS:
            self.back()
            return True
        return False

    def pointer(self, kind, x, y):
        if kind == "down":
            for i, w in enumerate(self.widgets):
                if w.hit(x, y):
                    self.pressed, self.focus = w, i
                    if isinstance(w, Slider):
                        w.down(x, y)
                    return
        elif kind == "move":
            if isinstance(self.pressed, Slider):
                self.pressed.move(x, y)
            elif self.pressed is None:                      # hover (mouse only)
                for i, w in enumerate(self.widgets):
                    if w.hit(x, y):
                        self.focus = i
        elif kind == "up":
            w, self.pressed = self.pressed, None
            if isinstance(w, Slider):
                w.up()
            elif isinstance(w, Button) and w.hit(x, y):
                self.kit.click_sound()
                w.activate()

    def update(self, dt):
        pass

    def draw(self, surf):
        raise NotImplementedError

    def resize(self):
        pass

    def _draw_widgets(self, surf):
        text = self.kit.text
        for i, w in enumerate(self.widgets):
            focused = i == self.focus
            if isinstance(w, Button):
                w.draw(surf, text, focused, self.pressed is w)
            else:
                w.draw(surf, text, focused)


class PauseScreen(Screen):
    """Layout (320x180):  title y8 | stats panel y32-66 | buttons y74,102,134 | hint y164  -  nothing overlaps."""

    def __init__(self, kit, get_stats, on_continue, on_give_up):
        super().__init__(kit)
        self.get_stats = get_stats
        self.on_continue = on_continue
        self.on_give_up = on_give_up
        self.resize()

    def resize(self):
        W, H = self.kit.W, self.kit.H
        bw, bh = min(152, W - 48), 20
        bx = (W - bw) // 2
        self.top = max(4, (H - 168) // 2)
        self.widgets = [
            Button((bx, self.top + 68, bw, bh), "CONTINUE", self._continue, "primary", 1, 182),
            Button((bx, self.top + 94, bw, bh), "SETTINGS", self._settings, "normal", 1, 182),
            Button((bx, self.top + 120, bw, bh), "GIVE UP", self._give_up, "danger", 1, 182),
        ]

    def _continue(self):
        self.kit.close_all()
        self.on_continue()

    def _settings(self):
        self.kit.push(SettingsScreen(self.kit))

    def _give_up(self):
        self.kit.push(ConfirmScreen(self.kit, "GIVE UP THIS RUN?", "YOUR GOLD IS KEPT",
                                    "GIVE UP", self._really_give_up, "KEEP PLAYING"))

    def _really_give_up(self):
        self.kit.close_all()
        self.on_give_up()

    def back(self):            # ESC / Android back = resume
        self._continue()

    def key(self, key):
        if key == pygame.K_p:
            self._continue()
            return True
        return super().key(key)

    def draw(self, surf):
        kit, text, W = self.kit, self.kit.text, self.kit.W
        top = self.top
        text(surf, "PAUSED", W // 2, top, WHITE, 3, "c")
        st = self.get_stats()
        panel = pygame.Rect(24, top + 24, W - 48, 34)
        draw_panel(surf, panel)
        cells = (("TIME", fmt_time(st["time"]), WHITE), ("KILLS", str(st["kills"]), WHITE),
                 ("LEVEL", str(st["level"]), WHITE), ("GOLD", "+%d" % st["gold"], YELLOW))
        cw = panel.w // len(cells)
        for i, (label, value, col) in enumerate(cells):
            cx = panel.x + i * cw + cw // 2
            text(surf, label, cx, panel.y + 6, GRAY, 1, "c")
            text(surf, value, cx, panel.y + 17, col, 2, "c")
            if i:
                pygame.draw.line(surf, DGRAY, (panel.x + i * cw, panel.y + 4), (panel.x + i * cw, panel.bottom - 5))
        self._draw_widgets(surf)
        text(surf, "ESC OR BACK = RESUME", W // 2, top + 158, GRAY, 1, "c")


class SettingsScreen(Screen):
    """Responsive settings panel with a compact control grid."""

    def __init__(self, kit):
        super().__init__(kit)
        self.resize()

    def resize(self):
        W, H = self.kit.W, self.kit.H
        self.panel_h = min(210, max(148, H - 28))
        self.top = max(8, (H - self.panel_h) // 2)
        margin = min(max(12, W // 7), 72)
        x, w = margin, max(120, W - margin * 2)
        # A slider row needs room for its label, track, and a clear gap before
        # the next label; 15px rows made each track strike through that text.
        gap = min(23, max(17, (self.panel_h - 68) // 5))
        first = self.top + 30
        slider_fields = (
            ("MASTER VOLUME", "master_volume"),
            ("MUSIC VOLUME", "music_volume"),
            ("SOUND FX VOLUME", "sfx_volume"),
            ("JOYSTICK SIZE", "joystick_size"),
        )
        self.widgets = [
            Slider((x, first + i * gap, w, 18), label,
                   lambda key=key: self.kit.get_setting(key),
                   lambda value, key=key: self.kit.set_setting(key, value),
                   self.kit.commit)
            for i, (label, key) in enumerate(slider_fields)
        ]
        toggle_y = first + 4 * gap + 7
        spacing = 4
        toggle_w = max(48, (W - 24 - spacing * 3) // 4)
        toggle_fields = (("FPS", "show_fps"), ("LOW FX", "low_fx"),
                         ("SHAKE", "screen_shake"), ("FLASH", "flash"))
        for i, (label, key) in enumerate(toggle_fields):
            rect = (12 + i * (toggle_w + spacing), toggle_y, toggle_w, 17)
            toggle = Toggle(
                rect, label + "  ",
                lambda key=key: self.kit.get_setting(key),
                lambda value, key=key: self.kit.set_setting(key, value),
                self.kit.commit)
            toggle.opacity = 180
            self.widgets.append(toggle)
        action_y = min(self.top + self.panel_h - 27, toggle_y + 24)
        action_w = min(106, (W - 40) // 2)
        self.widgets.extend((
            Button((W // 2 - action_w - 4, action_y, action_w, 20),
                   "RESET DEFAULTS", self.kit.reset_settings, "normal", 1, 180),
            Button((W // 2 + 4, action_y, action_w, 20), "BACK", self.back, "normal", 1, 180),
        ))

    def back(self):
        self.kit.commit()
        self.kit.pop()                     # returns to the screen that opened us (pause) or to the title (empty stack)

    def draw(self, surf):
        text, W = self.kit.text, self.kit.W
        draw_panel(surf, pygame.Rect(8, self.top + 24, W - 16, self.panel_h - 24),
                   opacity=145)
        text(surf, "SETTINGS", W // 2, self.top + 2, WHITE, 2, "c")
        self._draw_widgets(surf)
        text(surf, "ARROWS / DRAG  -  ESC BACK", W // 2, self.top + self.panel_h + 3, GRAY, 1, "c")


class ConfirmScreen(Screen):
    def __init__(self, kit, title, sub, yes_label, on_yes, no_label="CANCEL"):
        super().__init__(kit)
        self.title, self.sub = title, sub
        self._yes_callback = on_yes
        self.no_label, self.yes_label = no_label, yes_label
        self.resize()

    def resize(self):
        W, H = self.kit.W, self.kit.H
        self.top = (H - 86) // 2
        self.widgets = [
            Button((W // 2 - 104, self.top + 52, 100, 24), self.no_label, self.back, "primary", 1),
            Button((W // 2 + 4, self.top + 52, 100, 24), self.yes_label,
                   self._on_yes, "danger", 1),
        ]

    def _on_yes(self):
        self._yes_callback()

    def draw(self, surf):
        text, W = self.kit.text, self.kit.W
        draw_panel(surf, pygame.Rect(24, self.top, W - 48, 86))
        text(surf, self.title, W // 2, self.top + 10, WHITE, 2, "c")
        text(surf, self.sub, W // 2, self.top + 32, GRAY, 1, "c")
        self._draw_widgets(surf)


# ----------------------------------------------------------------------------
# The kit: stack + pointer handling + HUD pause button
# ----------------------------------------------------------------------------
class MenuKit:
    def __init__(self, W, H, draw_text, *, get_setting, set_setting, reset_settings,
                 save=None, preview_sfx=None, click_sfx=None, transform=None, use_finger_events=False):
        """
        draw_text      the game's text function
        get_setting/set_setting   read/write a normalized slider or Boolean setting by key
        reset_settings            restore defaults without modifying game progress
        save           called when a setting is committed (write the save file)
        preview_sfx    called after the SFX slider is released so the player hears the new level
        click_sfx      called on every button press (optional)
        transform      maps a raw (x, y) pointer position to logical coords (only needed if you scale manually)
        use_finger_events  leave False: SDL already turns touches into mouse events (correct even when letterboxed)
        """
        self.W, self.H, self.text = W, H, draw_text
        self.get_setting, self.set_setting = get_setting, set_setting
        self.reset_settings = reset_settings
        self._save, self._preview, self._click = save, preview_sfx, click_sfx
        self.transform = transform or (lambda p: p)
        self.use_finger_events = use_finger_events
        self.stack = []
        self.dim = pygame.Surface((W, H), pygame.SRCALPHA)
        self.dim.fill((8, 6, 20, 175))
        self.dim_solid = pygame.Surface((W, H), pygame.SRCALPHA)     # for menus opened over the title screen
        self.dim_solid.fill((8, 6, 20, 252))
        # in-run pause button (top-right, 24x24 = minimum comfortable touch target)
        self.hud_rect = pygame.Rect(W - 28, 2, 24, 24)
        self.hud_enabled = False
        self.on_pause_request = None
        self._hud_down = False
        self._hud_hover = False

    # -- state --------------------------------------------------------------
    @property
    def active(self):
        return bool(self.stack)

    def push(self, screen):
        self.stack.append(screen)

    def pop(self):
        if self.stack:
            self.stack.pop()

    def close_all(self):
        self.stack.clear()

    def open_pause(self, get_stats, on_continue, on_give_up):
        self.close_all()
        self.push(PauseScreen(self, get_stats, on_continue, on_give_up))

    def open_settings(self):
        self.push(SettingsScreen(self))

    def resize(self, W, H):
        self.W, self.H = max(1, int(W)), max(1, int(H))
        self.dim = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.dim.fill((8, 6, 20, 175))
        self.dim_solid = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.dim_solid.fill((8, 6, 20, 252))
        self.hud_rect = pygame.Rect(self.W - 28, 2, 24, 24)
        for screen in self.stack:
            screen.resize()

    def commit(self):
        if self._save:
            self._save()

    def commit_sfx(self):
        self.commit()
        if self._preview:
            self._preview()

    def click_sound(self):
        if self._click:
            self._click()

    # -- events -------------------------------------------------------------------
    def _pointer(self, ev):
        t = ev.type
        if t in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            if ev.button != 1:
                return None
            x, y = self.transform(ev.pos)
            return ("down" if t == pygame.MOUSEBUTTONDOWN else "up"), x, y
        if t == pygame.MOUSEMOTION:
            x, y = self.transform(ev.pos)
            return "move", x, y
        if self.use_finger_events and t in (pygame.FINGERDOWN, pygame.FINGERUP, pygame.FINGERMOTION):
            kind = {pygame.FINGERDOWN: "down", pygame.FINGERUP: "up", pygame.FINGERMOTION: "move"}[t]
            return kind, ev.x * self.W, ev.y * self.H
        return None

    def handle_event(self, ev):
        """True = the event was used by the menus; the game must ignore it."""
        if ev.type == pygame.KEYDOWN:
            return self.active and self.stack[-1].key(ev.key)
        ptr = self._pointer(ev)
        if ptr is None:
            return False
        kind, x, y = ptr
        if self.active:
            self.stack[-1].pointer(kind, x, y)
            return True
        if self.hud_enabled:                                   # the in-run pause button
            if kind == "move":
                self._hud_hover = self.hud_rect.collidepoint(x, y)
                return self._hud_hover
            if kind == "down" and self.hud_rect.collidepoint(x, y):
                self._hud_down = True
                return True
            if kind == "up" and self._hud_down:
                self._hud_down = False
                if self.hud_rect.collidepoint(x, y) and self.on_pause_request:
                    self.click_sound()
                    self.on_pause_request()
                return True
        return False

    # -- frame ----------------------------------------------------------------------
    def update(self, dt):
        if self.active:
            self.stack[-1].update(dt)

    def draw(self, surf, solid=False):
        """solid=True uses an almost opaque backdrop (use it over the title screen so its text doesn't ghost through)."""
        if self.active:
            surf.blit(self.dim_solid if solid else self.dim, (0, 0))
            self.stack[-1].draw(surf)

    def draw_hud_button(self, surf):
        """Call from the HUD while playing. Sits in the top-right corner: keep other HUD text left of hud_rect.x."""
        if not self.hud_enabled:
            return
        r = self.hud_rect
        pygame.draw.rect(surf, BLACK, r.inflate(2, 2))
        edge = (150, 140, 210) if self._hud_hover else PANEL_EDGE
        fill = (76, 68, 126) if self._hud_hover else (52, 46, 92)
        if self._hud_down:
            fill = (36, 32, 66)
        pygame.draw.rect(surf, edge, r)
        pygame.draw.rect(surf, fill, r.inflate(-2, -2))
        bar_h = 10
        pygame.draw.rect(surf, WHITE, (r.centerx - 4, r.centery - bar_h // 2, 3, bar_h))
        pygame.draw.rect(surf, WHITE, (r.centerx + 1, r.centery - bar_h // 2, 3, bar_h))

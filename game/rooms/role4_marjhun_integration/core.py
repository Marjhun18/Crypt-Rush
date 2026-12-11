from ...shared import *
from ...entities import *
from ...art import Art
from ...audio import Audio
from ...rooms.role1_onnillou_meta.content import META


class CoreMixin:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("CRYPT RUSH")
        # Resizable full-window playfield; logical dimensions track the window so portrait and landscape both use the whole screen.
        self.window = pygame.display.set_mode((W * SCALE, H * SCALE), pygame.RESIZABLE)
        self.canvas = pygame.Surface((W, H))
        self.clock = pygame.time.Clock()
        self.loading()
        self.art = Art()
        try:
            pygame.display.set_icon(self.art.icon)
        except pygame.error:
            pass
        self.audio = Audio()
        self.is_mobile = (sys.platform == "android" or
                          bool(os.environ.get("ANDROID_APP_PATH") or os.environ.get("ANDROID_ARGUMENT")) or
                          pygame.display.get_driver() == "android")
        self.save = load_save()
        self.state = "splash"
        self.intro_t = 0.0
        self.title_fade = 0.0
        splash_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "somehow_studios.jpg")
        self.splash_image = pygame.image.load(splash_path).convert()
        self.state_t = 0.0
        self.menu_i = 0
        self.shop_i = 0
        self.anim = 0.0
        self.real_dt = 1 / 60
        # Finger input is kept in the same 320x180 virtual coordinate space as
        # the game, so SDL's scaled/letterboxed display works on any aspect ratio.
        self.touch_id = None
        self.touch_origin = None
        self.touch_pos = None
        self.title_bats = [[random.uniform(0, W), random.uniform(20, H - 20), random.uniform(20, 50),
                            random.uniform(0, 6.28)] for _ in range(7)]
        self.p = None
        self.result = {}
        self.choices, self.sel = [], 0
        self.new_run(start=False)

    def loading(self):
        self.canvas.fill(BLACK)
        draw_text(self.canvas, "LOADING...", W // 2, H // 2 - 3, WHITE, 1, "c")
        self.present()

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
            if self.intro_t >= 2.0:
                self.set_state("title")
                self.title_fade = 0.55
        elif self.title_fade > 0:
            self.title_fade = max(0.0, self.title_fade - dt)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.quit()
            elif ev.type == pygame.KEYDOWN:
                self.on_key(ev.key)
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
            if length > 8:
                return dx / max(length, 24), dy / max(length, 24)
        return mx, my

    def finger_coords(self, ev):
        ww, wh = self.window.get_size()
        return ev.x * ww / SCALE, ev.y * wh / SCALE
    def on_finger_down(self, ev):
        """Mobile controls: drag on the left to move; tap UI to activate it."""
        x, y = self.finger_coords(ev)
        if self.state == "play":
            # A small pause target in the top-right; firing remains automatic.
            if x > W - 34 and y < 26:
                self.menu_i = 0
                self.set_state("pause")
            elif x < W * 0.58 and self.touch_id is None:
                self.touch_id = ev.finger_id
                self.touch_origin = self.touch_pos = (x, y)
            return
        if self.state == "title":
            if 78 <= y < 132:
                self.menu_i = max(0, min(2, int((y - 82) // 17)))
                self.on_key(pygame.K_RETURN)
            return
        if self.state == "shop":
            if y > H - 28:
                self.on_key(pygame.K_ESCAPE)
            elif y >= 40:
                self.shop_i = max(0, min(len(META) - 1, int((y - 42) // 17)))
                self.buy_meta(self.shop_i)
            return
        if self.state == "levelup":
            if 40 <= y <= 145 and self.choices:
                n = len(self.choices)
                cw, gap = 92, 8
                x0 = (W - (n * cw + (n - 1) * gap)) // 2
                i = int((x - x0) // (cw + gap))
                if 0 <= i < n and x <= x0 + i * (cw + gap) + cw:
                    self.sel = i
                    self.pick_upgrade()
            elif y > H - 20:
                self.on_key(pygame.K_r)
            return
        if self.state == "pause":
            if y > 103 and y < 125:
                self.on_key(pygame.K_g)
            else:
                self.on_key(pygame.K_RETURN)
            return
        if self.state in ("gameover", "victory") and self.state_t > 0.8:
            self.on_key(pygame.K_RETURN if y > H * .65 else pygame.K_ESCAPE)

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
                self.menu_i = (self.menu_i + (1 if down else -1)) % 3
                self.audio.play("select")
            elif confirm:
                self.audio.play("confirm")
                if self.menu_i == 0:
                    self.new_run(start=True)
                elif self.menu_i == 1:
                    self.set_state("shop")
                else:
                    self.quit()
        elif st == "shop":
            if up or down:
                self.shop_i = (self.shop_i + (1 if down else -1)) % len(META)
                self.audio.play("select")
            elif confirm:
                self.buy_meta(self.shop_i)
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
        elif st in ("gameover", "victory"):
            if self.state_t > 0.8:
                if confirm:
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

from .shared import *

# Chiptune arrangements are kept with the synthesizer that consumes them.
TRACKS = {
    "calm": dict(bpm=128, chords=[(45, (57, 60, 64)), (41, (53, 57, 60)), (48, (60, 64, 67)), (43, (55, 59, 62))]),
    "boss": dict(bpm=156, chords=[(45, (57, 60, 64)), (45, (57, 60, 64)), (41, (53, 57, 60)), (40, (52, 56, 59))]),
}
ARP = (0, 1, 2, 1, 2, 1, 0, 2)

class Audio:
    def __init__(self):
        self.ok = False
        self.muted = False
        self.music_volume = 0.34
        self.sfx_volume = 1.0
        self.sfx = {}
        self.music_cache = {}
        self.cool = {}
        self.music_name = None
        self._music_vol = 0.6
        self._sfx_vol = 0.8
        self._master_vol = 0.7
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            self.rate, _fmt, self.channels = pygame.mixer.get_init()
            pygame.mixer.set_reserved(1)
            self.mchan = pygame.mixer.Channel(0)
            self.ok = True
        except pygame.error:
            return
        self._build_sfx()
        for name in TRACKS:
            self._get_track(name)
        self.apply_volumes()

    def apply_volumes(self):
        if self.mchan:
            self.mchan.set_volume(self._master_vol * self._music_vol)

    def set_master_volume(self, vol):
        """Set master volume (affects both music and SFX)."""
        vol = clamp(vol, 0.0, 1.0)
        self._master_vol = vol
        self.apply_volumes()

    def set_music_volume(self, vol):
        """Set music volume (0.0 to 1.0)."""
        vol = clamp(vol, 0.0, 1.0)
        self._music_vol = vol
        self.apply_volumes()

    def set_sfx_volume(self, vol):
        """Set SFX volume (0.0 to 1.0)."""
        vol = clamp(vol, 0.0, 1.0)
        self._sfx_vol = vol

    # -- synthesis helpers ---------------------------------------------------
    def _sound(self, buf):
        data = array.array("h", (int(clamp(s, -1.0, 1.0) * 30000) for s in buf))
        if self.channels == 2:
            st = array.array("h", bytes(len(data) * 4))
            st[0::2] = data
            st[1::2] = data
            data = st
        return pygame.mixer.Sound(buffer=data.tobytes())

    def tone(self, freq, dur, wave="square", vol=0.3, slide=0.0, duty=0.5, noise=0.0, vib=False):
        r = self.rate
        n = max(1, int(r * dur))
        out = [0.0] * n
        ph = 0.0
        for i in range(n):
            t = i / n
            f = freq + slide * t
            if vib:
                f *= 1 + 0.04 * math.sin(i / r * 38)
            ph = (ph + f / r) % 1.0
            if wave == "square":
                s = 1.0 if ph < duty else -1.0
            elif wave == "tri":
                s = 4 * abs(ph - 0.5) - 1.0
            elif wave == "saw":
                s = 2 * ph - 1
            else:
                s = random.uniform(-1, 1)
            if noise:
                s = s * (1 - noise) + random.uniform(-1, 1) * noise
            out[i] = s * vol * (1 - t) ** 1.4 * min(1.0, i / 30.0)
        return out

    @staticmethod
    def seq(*parts):
        out = []
        for p in parts:
            out += p
        return out

    def _build_sfx(self):
        T, S, mk = self.tone, self.sfx, self._sound
        S["shoot"] = [mk(T(f, 0.07, "square", 0.09, slide=-f * 0.55, duty=0.25)) for f in (760, 820, 880)]
        S["hit"] = [mk(T(f, 0.05, "square", 0.12, slide=-f * 0.4, noise=0.6)) for f in (210, 250, 290)]
        S["kill"] = [mk(T(f, 0.12, "square", 0.13, slide=-f * 0.7, noise=0.5)) for f in (300, 340)]
        S["gem"] = [mk(self.seq(T(f, 0.04, "square", 0.08, duty=0.25), T(f * 1.5, 0.07, "square", 0.08, duty=0.25)))
                    for f in (880, 940, 1000)]
        S["hurt"] = [mk(T(230, 0.3, "saw", 0.24, slide=-170, noise=0.3))]
        S["levelup"] = [mk(self.seq(*[T(f, 0.07, "square", 0.13, duty=0.25) for f in (523, 659, 784, 1047)],
                                    T(1047, 0.2, "square", 0.13)))]
        S["nova"] = [mk(T(320, 0.35, "saw", 0.18, slide=-260, noise=0.4))]
        S["arc_spark"] = [mk(self.seq(T(980, 0.055, "square", 0.13, slide=-420, duty=0.2),
                                          T(620, 0.07, "noise", 0.11, noise=0.65)))]
        S["frost_nova"] = [mk(self.seq(T(740, 0.12, "tri", 0.12, slide=-260),
                                          T(360, 0.22, "tri", 0.13, slide=-150, vib=True)))]
        S["meteor_mark"] = [mk(self.seq(T(330, 0.12, "tri", 0.10, slide=120),
                                            T(520, 0.06, "square", 0.08, slide=-90)))]
        S["meteor"] = [mk(self.seq(T(130, 0.28, "noise", 0.22, noise=0.72),
                                       T(90, 0.22, "saw", 0.18, slide=-55)))]
        S["echo_shot"] = [mk(T(1120, 0.085, "square", 0.08, slide=-520, duty=0.2))]
        S["eye_shot"] = [mk(T(540, 0.10, "tri", 0.10, slide=240, vib=True))]
        S["eye_evolve"] = [mk(self.seq(T(440, 0.08, "square", 0.10, slide=220),
                                           T(660, 0.08, "square", 0.12, slide=330),
                                           T(990, 0.22, "tri", 0.15, vib=True)))]
        S["eye_laser"] = [mk(self.seq(T(1240, 0.09, "saw", 0.13, slide=-620),
                                         T(620, 0.12, "square", 0.10, slide=-180)))]
        S["eye_slash"] = [mk(T(860, 0.16, "noise", 0.14, slide=-420, noise=0.8))]
        S["eye_pulse"] = [mk(self.seq(T(180, 0.20, "tri", 0.18, slide=120),
                                         T(420, 0.13, "tri", 0.12, slide=-180)))]
        S["error404"] = [mk(self.seq(T(880, 0.14, "noise", 0.16, slide=-680, noise=0.9),
                                         T(220, 0.08, "square", 0.10, duty=0.18),
                                         T(1040, 0.04, "noise", 0.12, slide=-800, noise=0.95),
                                         T(110, 0.23, "saw", 0.20, slide=-80, noise=0.35)))]
        S["aegis"] = [mk(self.seq(T(480, 0.12, "tri", 0.12, slide=380),
                                      T(1080, 0.11, "square", 0.10, slide=-180)))]
        S["last_stand"] = [mk(self.seq(T(160, 0.17, "saw", 0.16, slide=180),
                                           T(520, 0.22, "square", 0.13, slide=220)))]
        S["pickup_veil"] = [mk(self.seq(T(740, 0.11, "tri", 0.10, slide=-180),
                                            T(1080, 0.13, "tri", 0.10, slide=120, vib=True)))]
        S["pickup_aegis"] = S["aegis"]
        S["pickup_haste"] = [mk(T(1320, 0.09, "square", 0.10, slide=-400, duty=0.2))]
        S["pickup_frenzy"] = [mk(self.seq(T(240, 0.09, "saw", 0.14, slide=180),
                                             T(360, 0.09, "saw", 0.13, slide=240)))]
        S["pickup_magnet"] = [mk(self.seq(T(460, 0.10, "tri", 0.11, slide=-140),
                                             T(700, 0.12, "tri", 0.10, slide=160)))]
        S["pickup_mend"] = [mk(self.seq(T(520, 0.08, "square", 0.10, duty=0.2),
                                            T(780, 0.1, "square", 0.11, duty=0.2),
                                            T(1040, 0.14, "tri", 0.10)))]
        S["boss"] = [mk(self.seq(T(110, 0.5, "saw", 0.28, vib=True, noise=0.1), T(82, 0.8, "saw", 0.28, vib=True)))]
        S["select"] = [mk(T(660, 0.04, "square", 0.10, duty=0.25))]
        S["confirm"] = [mk(self.seq(T(784, 0.05, "square", 0.12, duty=0.25), T(1175, 0.10, "square", 0.12, duty=0.25)))]
        S["buy"] = [mk(self.seq(T(988, 0.05, "square", 0.12, duty=0.25), T(1319, 0.05, "square", 0.12, duty=0.25),
                                T(1760, 0.12, "square", 0.12, duty=0.25)))]
        S["deny"] = [mk(T(120, 0.16, "square", 0.14, slide=-30))]
        S["win"] = [mk(self.seq(*[T(f, 0.11, "square", 0.14, duty=0.25) for f in (523, 659, 784, 1047, 784, 1047)],
                                T(1319, 0.5, "square", 0.14, duty=0.25)))]
        S["lose"] = [mk(self.seq(*[T(f, 0.2, "tri", 0.2) for f in (392, 349, 311, 262)], T(196, 0.6, "tri", 0.2)))]

    def _render_track(self, name):
        cfg = TRACKS[name]
        r = self.rate
        step = int(r * 60 / cfg["bpm"] / 4)
        out = []
        bp = lp = 0.0
        for root, triad in cfg["chords"]:
            for s in range(16):
                bf = midi_freq(root + (12 if s % 4 == 3 else 0))
                lf = midi_freq(triad[ARP[s % 8]] + 12 + (12 if s % 8 == 7 else 0))
                kick, snare, hat = s % 8 == 0, s % 8 == 4, s % 2 == 0
                kp = 0.0
                for j in range(step):
                    k = j / step
                    bp = (bp + bf / r) % 1.0
                    lp = (lp + lf / r) % 1.0
                    v = (4 * abs(bp - 0.5) - 1.0) * 0.17 * (1.0 - 0.25 * k)
                    v += (0.07 if lp < 0.25 else -0.07) * (1.0 - k)
                    if kick:
                        kp += (150 * (1 - k) + 45) / r
                        v += math.sin(6.2832 * kp) * 0.32 * (1 - k)
                    elif snare:
                        v += random.uniform(-1, 1) * 0.14 * (1 - k)
                    elif hat:
                        v += random.uniform(-1, 1) * 0.05 * (1 - k) ** 3
                    out.append(v)
        return out

    def _get_track(self, name):
        snd = self.music_cache.get(name)
        if snd is None:
            snd = self._sound(self._render_track(name))
            snd.set_volume(1.0)
            self.music_cache[name] = snd
        return snd

    def set_music_volume(self, value):
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or isinstance(value, float) and not math.isfinite(value)):
            value = 0.34
        self.music_volume = float(clamp(value, 0.0, 1.0))
        if self.ok:
            self.mchan.set_volume(self.music_volume)

    def set_sfx_volume(self, value):
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or isinstance(value, float) and not math.isfinite(value)):
            value = 1.0
        self.sfx_volume = float(clamp(value, 0.0, 1.0))
        for variations in self.sfx.values():
            for sound in variations:
                sound.set_volume(self.sfx_volume)

    # -- playback ------------------------------------------------------------
    def play(self, name):
        if not self.ok or self.muted:
            return
        now = pygame.time.get_ticks()
        if name in ("shoot", "hit", "kill", "gem") and now - self.cool.get(name, -999) < 45:
            return
        self.cool[name] = now
        snd = random.choice(self.sfx[name])
        sfx_vol = getattr(self, '_sfx_vol', 1.0)
        snd.set_volume(sfx_vol)
        snd.play()

    def music(self, name):
        if not self.ok:
            return
        if name == self.music_name and self.mchan.get_busy():
            return
        self.music_name = name
        self.mchan.stop()
        if name and not self.muted:
            self.mchan.set_volume(self.music_volume)
            self.mchan.play(self._get_track(name), loops=-1)

    def toggle_mute(self):
        self.muted = not self.muted
        if not self.ok:
            return
        if self.muted:
            self.mchan.stop()
            pygame.mixer.stop()
        else:
            self.mchan.play(self._get_track(self.music_name or "calm"), loops=-1)
        self.apply_volumes()

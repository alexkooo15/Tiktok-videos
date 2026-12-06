"""Shared building blocks for the 'Gestrandet' series (scenes, props, subtitles, voice timing, render)."""
import cairo, math, subprocess, sys, wave, random
import numpy as np
from film import (burst, W, H, FPS, clamp, seg, ease, eout, back, lerp, hexc, rrect, fill, shadow, glow,
                  text, algo, sparkle, LINE)
from produkt1 import kara, led
from insel1 import sky, sea, palm, beach, STARS

R = random.Random(5)

# ---------------- episode timing from voice files ----------------
class Ep:
    def __init__(self, folder, lines, tail=2.6, start=0.3, gap=0.35):
        """lines: list of (words, highlight_idx_tuple, extra_pause_before_seconds)"""
        self.folder = folder; self.lines = lines; self.lens = []; self.starts = []
        t = start
        for i, (w, hl, pause) in enumerate(lines):
            with wave.open(f"{folder}/l{i+1}.wav") as f: d = f.getnframes() / f.getframerate()
            t += pause
            self.starts.append(t); self.lens.append(d)
            t += d + gap
        self.dur = t + tail
    def S(self, i): return self.starts[i]
    def E(self, i): return self.starts[i] + self.lens[i]

    def subtitles(self, c, T, y=420, size=84):
        n = len(self.lines)
        for i, (words, hl, _) in enumerate(self.lines):
            t0 = self.starts[i]; end = self.starts[i + 1] if i + 1 < n else self.dur
            if not (t0 <= T < end): continue
            per = self.lens[i] / len(words) * 0.96
            chunks, cur = [], []
            for j, w in enumerate(words):
                cur.append(j)
                if len(cur) == 3 or (w.endswith((".", "!", "?", ":", ",", "“", "…")) and len(cur) >= 2): chunks.append(cur); cur = []
            if cur: chunks.append(cur)
            idx = int((T - t0) / per)
            for ch in chunks:
                if ch[0] <= max(0, idx) <= ch[-1] or (idx > ch[-1] and ch is chunks[-1]):
                    kara(c, T, t0 + ch[0] * per, [words[j] for j in ch], per=per, y=y, size=size,
                         hl=tuple(k for k, j in enumerate(ch) if j in hl))

    def voice_track(self, path):
        SR = 44100; out = np.zeros(int(SR * self.dur))
        for i in range(len(self.lines)):
            with wave.open(f"{self.folder}/l{i+1}.wav") as f:
                x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768
            a = int(self.starts[i] * SR); out[a:a + len(x)] += x[:len(out) - a]
        with wave.open(path, "w") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------------- backgrounds ----------------
def night_bg(c, t, moon=(870, 760)):
    sky(c, [(0, "#03040c"), (0.6, "#0b1430"), (1, "#121b3a")])
    for sx, sy, r in STARS:
        c.arc(sx, sy, r, 0, 2 * math.pi); fill(c, (1, 1, 1, 0.4 + 0.4 * math.sin(t * 2 + sx)))
    if moon: c.arc(moon[0], moon[1], 60, 0, 2 * math.pi); fill(c, "#f3efd2")
    sea(c, t, 1000, ["#0d1d3d", "#0b1834", "#08122a"], amp=10)

def sand(c, col="#e8c98a", y=1200):
    c.move_to(0, y + 10)
    for x in range(0, W + 41, 40): c.line_to(x, y + math.sin(x / 200) * 25)
    c.line_to(W, H); c.line_to(0, H); c.close_path(); fill(c, col)

def day_bg(c, t):
    beach(c, t, [(0, "#7cc6f0"), (0.6, "#ffd9b0"), (1, "#ffe9c9")], sun=(260, 640, "#fff2b0"))

def sunset_bg(c, t):
    beach(c, t, [(0, "#3b2a6b"), (0.45, "#e0607e"), (0.62, "#ffb36b"), (1, "#ffd59a")], sun=(540, 1000, "#ffcf6b"),
          seacols=("#c45a7a", "#9a4870", "#6e3a66"))

LEAVES = [(R.uniform(-60, 1140), R.uniform(500, 1500), R.uniform(0.7, 1.5), R.uniform(0, 6.28)) for _ in range(26)]
def jungle_bg(c, t, dark=0.0, rustle=0.0):
    sky(c, [(0, "#0f3b2a"), (0.5, "#1c5a3a"), (1, "#2a6a3e")])
    for i, (x, y, s, a) in enumerate(LEAVES):
        sh = math.sin(t * 30 + i) * 0.15 * rustle if y < 900 else 0
        c.save(); c.translate(x, y); c.rotate(a + math.sin(t * 0.8 + i) * 0.05 + sh); c.scale(s, s)
        c.move_to(0, 0); c.curve_to(60, -70, 170, -60, 230, 0); c.curve_to(170, 50, 60, 60, 0, 0)
        fill(c, (0.08 + 0.05 * (i % 3), 0.35 + 0.08 * (i % 4), 0.18, 0.9)); c.restore()
    c.move_to(0, 1380)
    for x in range(0, W + 41, 40): c.line_to(x, 1370 + math.sin(x / 150) * 15)
    c.line_to(W, H); c.line_to(0, H); c.close_path(); fill(c, "#4a3a22")
    for vx in (150, 520, 900):
        c.move_to(vx, 0); c.curve_to(vx + 40, 300, vx - 40, 500, vx + 10, 760 + math.sin(t + vx) * 10)
        c.set_line_width(10); c.set_source_rgba(0.12, 0.3, 0.12, 1); c.stroke()
    if dark: c.set_source_rgba(0, 0, 0.05, dark); c.paint()

def cliff_bg(c, t):
    sky(c, [(0, "#8fd0f2"), (0.7, "#cfe9f5"), (1, "#e9f4f7")])
    sea(c, t, 1150, ["#2bb3c9", "#1e98b3", "#177f9b"], amp=8)
    c.move_to(0, 1320); c.line_to(0, H); c.line_to(W, H); c.line_to(W, 1180); c.curve_to(800, 1150, 400, 1260, 0, 1320); c.close_path(); fill(c, "#8a7a68")
    c.move_to(0, 1320); c.curve_to(400, 1260, 800, 1150, W, 1180); c.set_line_width(14); c.set_source_rgba(0.3, 0.6, 0.25, 1); c.stroke()

def interior_bg(c, t, lamp=1.0):
    c.set_source_rgba(*hexc("#5a3a22")); c.paint()
    for x in range(0, W, 120):
        c.rectangle(x, 0, 116, H); fill(c, (0.42 + 0.03 * ((x // 120) % 3), 0.27, 0.15, 1))
        c.move_to(x + 116, 0); c.line_to(x + 116, H); c.set_line_width(4); c.set_source_rgba(0, 0, 0, 0.35); c.stroke()
    c.rectangle(0, 1400, W, H); fill(c, "#3a2614")
    if lamp: glow(c, 540, 700, 900, "#ffb347", 0.35 * lamp)

RAIN = [(R.uniform(0, W), R.uniform(0, H), R.uniform(0.8, 1.4)) for _ in range(160)]
def rain(c, t, a=1.0, wind=300):
    c.set_line_width(3)
    for rx, ry, sp in RAIN:
        y = (ry + t * 1800 * sp) % H; x = (rx - t * wind * sp) % W
        c.move_to(x, y); c.line_to(x - 12 * wind / 300, y + 45); c.set_source_rgba(0.7, 0.8, 1, 0.35 * a); c.stroke()

def storm_bg(c, t):
    sky(c, [(0, "#05060d"), (0.55, "#111832"), (1, "#0a0f22")])
    sea(c, t, 1100, ["#0d1a3a", "#0a1530", "#071026"], amp=40, speed=3)
    sand(c, "#3e3650", 1230)

def lightning(c, T, times, dur=0.35):
    for lt in times:
        f = seg(T, lt, lt + dur)
        if 0 < f < 1:
            c.set_source_rgba(0.9, 0.95, 1, (1 - f) * 0.7); c.paint()
            c.move_to(760, 0); c.line_to(700, 260); c.line_to(780, 280); c.line_to(690, 560)
            c.set_line_width(10); c.set_source_rgba(1, 1, 1, 1 - f); c.stroke()

def lowtide_bg(c, t, tide=0.0, path=1.0):
    """tide 0 = path dry, 1 = flooded"""
    sky(c, [(0, "#ffb88a"), (0.5, "#ffd9b0"), (1, "#ffe9c9")])
    c.arc(800, 640, 90, 0, 2 * math.pi); fill(c, "#fff2b0")
    sea(c, t, 900, ["#5fb6c9", "#3fa0b8", "#2a8aa6"], amp=8)
    if path > 0:
        c.move_to(540 - 60, 900); c.line_to(540 + 60, 900); c.line_to(540 + 320, H); c.line_to(540 - 320, H); c.close_path()
        fill(c, (0.91, 0.79, 0.54, path))
    if tide > 0:
        wy = lerp(H + 50, 1150, tide)
        c.move_to(0, H)
        for x in range(0, W + 41, 40): c.line_to(x, wy + math.sin(x / 90 + t * 3) * 14)
        c.line_to(W, H); c.close_path(); fill(c, (0.18, 0.55, 0.7, 0.85))

# ---------------- characters ----------------
def strichi(c, x, y, s, t, **kw): algo(c, x, y, s, t, **kw)
def kumpel(c, x, y, s, t, **kw): algo(c, x, y, s, t, shirt="#7cc35a", **kw)
def kalle(c, x, y, s, t, **kw):
    algo(c, x, y, s, t, shirt="#e8843a", **kw)
    c.save(); c.translate(x, y); c.scale(s, s)
    # beard
    c.move_to(-62, -120); c.curve_to(-70, -40, -30, -15, 0, -10); c.curve_to(30, -15, 70, -40, 62, -120)
    c.curve_to(40, -100, 20, -95, 0, -100); c.curve_to(-20, -95, -40, -100, -62, -120); c.close_path()
    c.set_source_rgba(0.82, 0.82, 0.85, 1); c.fill_preserve(); c.set_line_width(5); c.set_source_rgba(*LINE); c.stroke()
    # straw hat
    c.save(); c.translate(0, -200); c.scale(1, 0.32); c.arc(0, 0, 130, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*hexc("#e2c26b")); c.fill_preserve(); c.set_line_width(5); c.set_source_rgba(*LINE); c.stroke()
    c.move_to(-70, -205); c.curve_to(-60, -290, 60, -290, 70, -205); c.close_path()
    c.set_source_rgba(*hexc("#e2c26b")); c.fill_preserve(); c.set_line_width(5); c.set_source_rgba(*LINE); c.stroke()
    c.rectangle(-70, -228, 140, 16); fill(c, "#b14a3a")
    c.restore()

# ---------------- props ----------------
def footprints(c, k, x0=380, y0=1780, x1=900, y1=1450, n=10, scale=1.0, col=(0.33, 0.2, 0.08)):
    for i in range(n):
        a = clamp(k * n - i)
        if a <= 0: continue
        x = lerp(x0, x1, i / (n - 1)) + (22 if i % 2 else -22) * scale; y = lerp(y0, y1, i / (n - 1))
        c.save(); c.translate(x, y); c.rotate(math.atan2(y1 - y0, x1 - x0) + math.pi / 2); c.scale(scale, scale)
        c.save(); c.scale(0.6, 1); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore(); fill(c, (*col, 0.85 * a))
        for tx in (-22, -8, 6, 20):
            c.arc(tx * 0.6, -40, 7, 0, 2 * math.pi); fill(c, (*col, 0.85 * a))
        c.restore()

def firepit(c, x, y, t, warm=1.0, smoke=1.0, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for i in range(7):
        a = i / 7 * math.pi * 2
        c.arc(math.cos(a) * 95, math.sin(a) * 30, 22, 0, 2 * math.pi); fill(c, "#7d7a78")
    c.move_to(-60, 0); c.line_to(60, -20); c.move_to(-50, -25); c.line_to(55, 5)
    c.set_line_width(16); c.set_source_rgba(0.2, 0.15, 0.12, 1); c.stroke()
    if warm > 0:
        glow(c, 0, -5, 90, "#ff7a2a", 0.55 * warm * (0.8 + 0.2 * math.sin(t * 9)))
    if smoke > 0:
        for i in range(4):
            ph = (t * 0.4 + i / 4) % 1
            c.arc(math.sin(ph * 6 + i) * 20, -40 - ph * 320, 14 + ph * 30, 0, 2 * math.pi); fill(c, (0.85, 0.85, 0.9, 0.35 * (1 - ph) * smoke))
    c.restore()

def coconut(c, x, y, s=1.0, rot=0.0, msg=None):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.arc(0, 0, 70, 0, 2 * math.pi); c.set_source_rgba(*hexc("#6b4423")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    for a in (0.3, 1.2, 2.3, 3.6, 4.8):
        c.move_to(math.cos(a) * 30, math.sin(a) * 30); c.line_to(math.cos(a) * 60, math.sin(a) * 60)
        c.set_line_width(3); c.set_source_rgba(0.3, 0.18, 0.08, 1); c.stroke()
    if msg:
        parts = msg.split(" ")
        for i, p in enumerate(parts):
            text(c, p, 0, 14 + (i - (len(parts) - 1) / 2) * 36, 34, "#ffe9c9", font="Archivo Black")
    c.restore()

def bag(c, x, y, s=1.0, open_=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -60, -70, 120, 140, 30); c.set_source_rgba(*hexc("#b0743f")); c.fill_preserve(); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    c.save(); c.translate(0, -70); c.rotate(-1.2 * open_)
    rrect(c, -60, -10, 120, 40, 14); c.set_source_rgba(*hexc("#8a5a30")); c.fill_preserve(); c.stroke(); c.restore()
    c.restore()

def item_card(c, T, t0, x, y, label, draw_fn):
    k = back(seg(T, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    rrect(c, -150, -150, 300, 300, 34); fill(c, "#ffffff")
    c.set_line_width(8); rrect(c, -150, -150, 300, 300, 34); c.set_source_rgba(*LINE); c.stroke()
    draw_fn(c)
    text(c, label, 0, 120, 38, "#16161a", font="DM Sans", bold=True)
    c.restore()

def draw_rope(c):
    for i in range(4):
        c.save(); c.translate(0, -20); c.scale(1, 0.6); c.arc(0, 0, 70 - i * 14, 0, 2 * math.pi); c.restore()
        c.set_line_width(12); c.set_source_rgba(*hexc("#c49a5a")); c.stroke()
def draw_flashlight(c):
    c.save(); c.rotate(-0.5)
    rrect(c, -70, -22, 120, 44, 12); fill(c, "#2b2e3a"); rrect(c, 40, -32, 34, 64, 10); fill(c, "#40455a")
    glow(c, 80, 0, 50, "#fe2c55", 0.7); c.restore()
def draw_flaregun(c):
    c.save(); c.translate(0, -15)
    rrect(c, -80, -35, 140, 50, 16); fill(c, "#ff6b2a")
    c.move_to(-30, 15); c.line_to(0, 15); c.line_to(-10, 80); c.line_to(-45, 80); c.close_path(); fill(c, "#ff6b2a")
    rrect(c, 55, -30, 30, 40, 8); fill(c, "#333333")
    c.restore()

def flaregun_hand(c, x, y, rot=-0.6):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(0.6, 0.6); draw_flaregun(c); c.restore()

def ship(c, x, y, s=1.0, lights=1.0, t=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-120, 0); c.line_to(120, 0); c.line_to(90, 40); c.line_to(-90, 40); c.close_path(); fill(c, (0.05, 0.06, 0.12, 1))
    rrect(c, -50, -50, 90, 50, 6); fill(c, (0.05, 0.06, 0.12, 1)); c.rectangle(10, -90, 16, 40); fill(c, (0.05, 0.06, 0.12, 1))
    if lights > 0:
        for lx in (-30, -5, 20):
            glow(c, lx, -25, 26, "#ffe8a0", 0.9 * lights); c.arc(lx, -25, 5, 0, 2 * math.pi); fill(c, (1, 0.95, 0.7, lights))
        if int(t * 2) % 2: glow(c, 18, -95, 30, "#ff4040", 0.9 * lights)
    c.restore()

def flare_arc(c, x0, y0, k, t):
    if k <= 0: return
    x = lerp(x0, x0 + 120, k); y = y0 - math.sin(min(k, 1) * math.pi * 0.5) * 1100
    for i in range(12):
        kk = max(0, k - i * 0.02)
        xx = lerp(x0, x0 + 120, kk); yy = y0 - math.sin(min(kk, 1) * math.pi * 0.5) * 1100
        c.arc(xx, yy, 10 - i * 0.6, 0, 2 * math.pi); fill(c, (1, 0.4, 0.2, 0.8 - i * 0.06))
    glow(c, x, y, 160, "#ff3a2a", 0.9)

def cliff_watcher(c, x, y, a=1.0):
    c.save(); c.translate(x, y)
    c.move_to(-300, 900); c.line_to(-40, -30); c.line_to(200, 10); c.line_to(420, 900); c.close_path(); fill(c, (0.03, 0.02, 0.04, 1))
    c.move_to(30, -30); c.line_to(30, -140); c.set_line_width(14); c.set_source_rgba(0, 0, 0, a); c.stroke()
    c.arc(30, -175, 34, 0, 2 * math.pi); fill(c, (0, 0, 0, a))
    c.save(); c.translate(30, -205); c.scale(1, 0.3); c.arc(0, 0, 60, 0, 2 * math.pi); c.restore(); fill(c, (0, 0, 0, a))
    c.move_to(30, -110); c.line_to(-10, -60); c.move_to(30, -110); c.line_to(70, -60)
    c.move_to(30, -40); c.line_to(5, 0); c.move_to(30, -40); c.line_to(55, 0); c.set_line_width(10); c.stroke()
    c.restore()

def shack(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for i in range(6):
        rrect(c, -230, -260 + i * 46, 460, 42, 6); fill(c, (0.55 - 0.03 * (i % 2), 0.38, 0.22, 1))
    c.move_to(-260, -250); c.line_to(0, -400); c.line_to(260, -250); c.close_path(); fill(c, "#6b4a2a")
    c.arc(150, -140, 50, 0, 2 * math.pi); c.set_line_width(10); c.set_source_rgba(0.3, 0.2, 0.1, 1); c.stroke()
    for a in range(8):
        aa = a / 8 * 2 * math.pi
        c.move_to(150, -140); c.line_to(150 + math.cos(aa) * 70, -140 + math.sin(aa) * 70); c.set_line_width(6); c.stroke()
    rrect(c, -80, -170, 110, 170, 8); fill(c, "#2a1a0e")
    c.restore()

def diary(c, x, y, s, T, t0, number):
    k = back(seg(T, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k)
    rrect(c, -300, -200, 600, 400, 18); fill(c, "#f3e6c4")
    c.move_to(0, -200); c.line_to(0, 200); c.set_line_width(5); c.set_source_rgba(0.5, 0.4, 0.3, 1); c.stroke()
    for i in range(6):
        c.move_to(-270, -120 + i * 50); c.line_to(-30, -120 + i * 50); c.move_to(30, -120 + i * 50); c.line_to(270, -120 + i * 50)
        c.set_line_width(2); c.set_source_rgba(0.6, 0.55, 0.45, 1); c.stroke()
    text(c, f"Tag {number}", 150, -40, 70, "#8a2a1a", font="Archivo Black")
    text(c, "…sie kommen", 150, 60, 34, "#5a4a3a", font="DM Sans", bold=True)
    c.restore()

def map_card(c, x, y, s, T, t0, xk=1.0):
    k = back(seg(T, t0, t0 + 0.4))
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k); c.rotate(-0.03)
    rrect(c, -340, -260, 680, 520, 24); fill(c, "#ead7a8")
    c.set_line_width(8); rrect(c, -340, -260, 680, 520, 24); c.set_source_rgba(0.45, 0.32, 0.18, 1); c.stroke()
    c.rectangle(-300, -220, 600, 440); fill(c, "#8fc7d6")
    c.move_to(-280, 120); c.curve_to(-220, -30, -80, -40, -60, 60); c.curve_to(-50, 160, -200, 200, -280, 120); fill(c, "#d9b878")
    for i in range(7):
        c.arc(-60 + i * 45, 60 - i * 22, 5, 0, 2 * math.pi); fill(c, (0.35, 0.2, 0.1, 1))
    if xk > 0:
        c.save(); c.translate(230, -90); c.scale(xk, xk)
        c.move_to(-40, -40); c.line_to(40, 40); c.move_to(40, -40); c.line_to(-40, 40); c.set_line_width(18); c.set_source_rgba(0.85, 0.1, 0.1, 1); c.stroke()
        c.restore()
    c.restore()

def crate(c, x, y, s=1.0, open_=0.0, sunk=0.0):
    c.save(); c.translate(x, y + sunk * 60); c.scale(s, s)
    rrect(c, -120, -90, 240, 180, 10); c.set_source_rgba(*hexc("#8a5a30")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    for yy in (-30, 30):
        c.move_to(-120, yy); c.line_to(120, yy); c.set_line_width(5); c.stroke()
    c.save(); c.translate(-120, -90); c.rotate(-1.3 * open_)
    rrect(c, 0, -30, 240, 34, 8); c.set_source_rgba(*hexc("#7a4e28")); c.fill_preserve(); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    c.restore(); c.restore()

def radio(c, x, y, s, t, on=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -110, -80, 220, 160, 18); c.set_source_rgba(*hexc("#3e4a3a")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    c.move_to(70, -80); c.line_to(110, -220); c.set_line_width(8); c.stroke()
    c.arc(-50, 0, 40, 0, 2 * math.pi); fill(c, "#2a2f28")
    for i in range(4):
        c.move_to(-80, -30 + i * 20); c.line_to(-20, -30 + i * 20); c.set_line_width(3); c.set_source_rgba(0.5, 0.55, 0.5, 1); c.stroke()
    rrect(c, 20, -40, 70, 34, 6); fill(c, (0.4, 1, 0.5, 0.3 + 0.7 * on * (0.5 + 0.5 * math.sin(t * 12))))
    if on > 0:
        for i in range(3):
            ph = (t * 1.5 + i / 3) % 1
            c.arc(110, -220, 30 + ph * 140, -1.2, -0.2); c.set_line_width(5); c.set_source_rgba(0.5, 1, 0.6, (1 - ph) * on); c.stroke()
    c.restore()

def boat(c, x, y, s=1.0, t=0.0):
    c.save(); c.translate(x, y + math.sin(t * 2) * 8); c.scale(s, s)
    c.move_to(-220, -20); c.line_to(220, -20); c.line_to(170, 70); c.line_to(-170, 70); c.close_path()
    c.set_source_rgba(*hexc("#e8eef7")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    c.rectangle(-220, -20, 440, 22); fill(c, "#fe2c55")
    rrect(c, -80, -110, 140, 90, 10); c.set_source_rgba(*hexc("#e8eef7")); c.fill_preserve(); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    c.arc(-35, -65, 18, 0, 2 * math.pi); fill(c, "#8fd0f2"); c.arc(15, -65, 18, 0, 2 * math.pi); fill(c, "#8fd0f2")
    c.restore()

def poll(c, T, t0, title, options):
    k = back(seg(T, t0, t0 + 0.4))
    if k <= 0: return
    c.save(); c.translate(540, 1000); c.scale(k, k)
    h = 150 + 120 * len(options)
    rrect(c, -400, -h / 2, 800, h, 40); fill(c, "#ffffff")
    c.set_line_width(8); rrect(c, -400, -h / 2, 800, h, 40); c.set_source_rgba(*LINE); c.stroke()
    text(c, title, 0, -h / 2 + 90, 56, "#16161a", font="Archivo Black")
    cols = ["#2bbf4a", "#fe2c55", "#2b8cff", "#ffc21a"]
    for i, o in enumerate(options):
        yy = -h / 2 + 150 + i * 120
        rrect(c, -340, yy, 680, 96, 48); fill(c, cols[i % 4])
        text(c, o, 0, yy + 64, 52, "#ffffff", font="Archivo Black")
    c.restore()

def counter(c, x, y, label, value, col, scale=0.62, unit="", blink=1.0):
    c.save(); c.translate(x, y); c.scale(scale, scale); c.translate(-235, -125)
    led(c, 0, 0, label, value, col, blink, unit=unit); c.restore()

def timer_card(c, x, y, secs, col="#e5243f", label="FLUT IN"):
    m, s = divmod(max(0, int(secs)), 60)
    c.save(); c.translate(x, y)
    rrect(c, -230, -90, 460, 180, 18); fill(c, "#101012")
    c.set_line_width(8); rrect(c, -230, -90, 460, 180, 18); c.set_source_rgba(*LINE); c.stroke()
    text(c, label, 0, -45, 34, "#ffffff", font="DM Sans", bold=True)
    text(c, f"{m:02d}:{s:02d}", 0, 60, 110, col, font="DejaVu Sans Mono", bold=True)
    c.restore()

def daytag(c, label):
    rrect(c, 60, 600, 230, 80, 22); fill(c, (0, 0, 0, 0.4))
    text(c, label, 175, 662, 56, "#ffcf5c")

def endcard(c, T, t0, line2):
    if T < t0: return
    c.set_source_rgba(0, 0, 0, 0.55 * eout(seg(T, t0, t0 + 0.3))); c.paint()
    k2 = back(seg(T, t0 + 0.1, t0 + 0.5)); pul = 1 + 0.05 * math.sin(T * 9)
    c.save(); c.translate(540, 1150); c.scale(k2 * pul, k2 * pul)
    rrect(c, -330, -80, 660, 160, 80); fill(c, "#fe2c55")
    text(c, "+ FOLGEN", 0, 38, 100, "#ffffff"); c.restore()
    text(c, line2, 540, 1330, 54, (1, 1, 1, clamp(k2)), font="DM Sans", bold=True)

def vignette(c, a=0.45):
    g = cairo.RadialGradient(540, 960, 500, 540, 960, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    c.set_source(g); c.paint()

def shake_at(T, events):
    amp = 0
    for t0, d, a in events:
        if t0 <= T < t0 + d: amp = max(amp, a * (1 - (T - t0) / d))
    return amp

def fade_black(c, T, t_cut, d=0.15):
    x = abs(T - t_cut)
    if x < d: c.set_source_rgba(0, 0, 0, 1 - x / d); c.paint()

# ---------------- render ----------------
def render(frame_fn, dur, path, only=None, prefix="out/x"):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    if only is not None:
        for T in only:
            c.save(); frame_fn(c, T); c.restore(); surf.write_to_png(f"{prefix}_{T:05.2f}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        c.save(); frame_fn(c, i / FPS); c.restore(); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait(); assert p.returncode == 0

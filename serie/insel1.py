import cairo, math, random, subprocess, sys
from film import (burst, W, H, FPS, clamp, seg, ease, eout, back, lerp, hexc, rrect, fill, shadow, glow,
                  text, caption, algo, sparkle)

DUR = 26.0
random.seed(7)

def sky(c, stops):
    g = cairo.LinearGradient(0, 0, 0, H)
    for o, col in stops: g.add_color_stop_rgb(o, *hexc(col)[:3])
    c.set_source(g); c.paint()

def sea(c, t, y0, cols, amp=18, speed=1.0, layers=3):
    for i in range(layers):
        y = y0 + i * 70
        c.move_to(0, H)
        for x in range(0, W + 41, 40):
            c.line_to(x, y + math.sin(x / 120 + t * speed * (1 + i * 0.3) + i) * amp * (1 + i * 0.4))
        c.line_to(W, H); c.close_path(); fill(c, cols[min(i, len(cols) - 1)])

def daycounter(c, label):
    rrect(c, 60, 600, 200, 80, 22); fill(c, (0, 0, 0, 0.4))
    text(c, label, 160, 662, 56, "#ffcf5c")

def palm(c, x, y, t, sc=1.0, col="#2e9e5b", trunk="#8a5a3c"):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.move_to(0, 0); c.curve_to(10, -150, -30, -300, 10, -460); c.set_line_width(38); c.set_source_rgba(*hexc(trunk)); c.stroke()
    sway = math.sin(t * 1.5) * 0.06
    for i in range(6):
        a = -math.pi / 2 + (i - 2.5) * 0.55 + sway
        c.save(); c.translate(10, -460); c.rotate(a)
        c.move_to(0, 0); c.curve_to(80, -40, 170, -10, 230, 60); c.curve_to(160, 10, 80, 10, 0, 0); fill(c, col); c.restore()
    c.restore()

# ---------- S1: storm (0 - 4.2) ----------
RAIN = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.8, 1.4)) for _ in range(140)]
def s1(c, t):
    sky(c, [(0, "#05060d"), (0.55, "#111832"), (1, "#0a0f22")])
    sea(c, t, 1180, ["#0d1a3a", "#0a1530", "#071026"], amp=45, speed=3)
    # boat
    rock = math.sin(t * 3.2) * 0.22
    bx, by = 540, 1170 + math.sin(t * 3.2 + 1) * 30
    c.save(); c.translate(bx, by); c.rotate(rock)
    algo(c, 0, -160, 0.75, t, eyes=1, mouth="o", arms=(1, 1), look=(0, -0.5), legs=False)
    c.move_to(-230, -40); c.line_to(230, -40); c.line_to(170, 60); c.line_to(-170, 60); c.close_path(); fill(c, "#7a4a2e")
    c.move_to(-230, -40); c.line_to(230, -40); c.set_line_width(14); c.set_source_rgba(*hexc("#5a3420")); c.stroke()
    c.restore()
    sea(c, t + 2, 1290, ["#0b1834"], amp=40, speed=3.5, layers=1)
    # rain
    c.set_line_width(3)
    for rx, ry, sp in RAIN:
        y = (ry + t * 1800 * sp) % H; x = (rx - t * 300 * sp) % W
        c.move_to(x, y); c.line_to(x - 12, y + 45); c.set_source_rgba(0.7, 0.8, 1, 0.35); c.stroke()
    # big wave
    k = ease(seg(t, 3.2, 4.0))
    if k > 0:
        top = lerp(H + 100, -200, k)
        c.move_to(0, H)
        for x in range(0, W + 41, 40): c.line_to(x, top + math.sin(x / 90 + t * 5) * 60)
        c.line_to(W, H); c.close_path(); fill(c, "#163a6e")
    for lt in (0.9, 2.5):
        f = seg(t, lt, lt + 0.35)
        if 0 < f < 1:
            c.set_source_rgba(0.9, 0.95, 1, (1 - f) * 0.8); c.paint()
            c.move_to(760, 0); c.line_to(700, 260); c.line_to(780, 280); c.line_to(690, 560)
            c.set_line_width(10); c.set_source_rgba(1, 1, 1, 1 - f); c.stroke()
    caption(c, t, [("ER HATTE NUR", None), ("1 GEGENSTAND DABEI…", "#ffcf5c")], 0.1, y=420, size=88)
    burst(c, 540, 1000, 230, "WUSCH!", k=back(seg(t, 3.3, 3.6)))
    if t > 3.9:
        c.set_source_rgba(1, 1, 1, seg(t, 3.9, 4.2)); c.paint()

# ---------- S2: beach morning (4.2 - 11.2) ----------
def beach(c, t, stops, sun=None, seacols=("#2bb3c9", "#1e98b3", "#177f9b")):
    sky(c, stops)
    if sun: glow(c, sun[0], sun[1], 260, sun[2], 0.6); c.arc(sun[0], sun[1], 90, 0, 2 * math.pi); fill(c, sun[2])
    sea(c, t, 1000, list(seacols), amp=10, speed=1)
    c.move_to(0, 1210)
    for x in range(0, W + 41, 40): c.line_to(x, 1200 + math.sin(x / 200) * 25)
    c.line_to(W, H); c.line_to(0, H); c.close_path(); fill(c, "#e8c98a")
    c.move_to(0, 1205)
    for x in range(0, W + 41, 40): c.line_to(x, 1195 + math.sin(x / 200) * 25 + math.sin(t * 2) * 8)
    c.set_line_width(10); c.set_source_rgba(1, 1, 1, 0.7); c.stroke()
    palm(c, 880, 1300, t)

def s2(c, t):
    beach(c, t, [(0, "#7cc6f0"), (0.6, "#ffd9b0"), (1, "#ffe9c9")], sun=(260, 640, "#fff2b0"))
    c.set_source_rgba(1, 1, 1, 1 - seg(t, 0, 0.5)); c.paint()
    stand = ease(seg(t, 1.8, 2.4))
    x, y = 470, lerp(1440, 1270, stand)
    tilt = lerp(-math.pi / 2, 0, stand)
    look = (0, 0)
    if 2.4 < t < 3.4: look = (-1 if t < 2.9 else 1, 0)
    phone = t > 3.4
    dead = t > 5.0
    mouth = "sleep" if t < 1.2 else ("o" if t < 3.4 else ("smile" if t < 4.3 else ("o" if not dead else "sad")))
    eyes = 0 if t < 1.2 else 1
    if 1.2 < t < 1.8: eyes = 1 if int(t * 6) % 3 else 0.1
    algo(c, x, y, 1.25, t, eyes=eyes, mouth=mouth, look=look if not phone else (0.6, 0.5), tilt=tilt,
         arms=(0.25, 0.75 if phone else 0.25))
    if phone:
        k = back(seg(t, 3.4, 3.7))
        c.save(); c.translate(x + 150, y - 70); c.scale(k, k); c.rotate(-0.15)
        rrect(c, -55, -95, 110, 190, 18); fill(c, "#1c1e2c")
        rrect(c, -45, -80, 90, 160, 10); fill(c, "#0b0c12" if dead else "#e9f6ff")
        if not dead:
            rrect(c, -28, -20, 50, 28, 5); c.set_line_width(4); c.set_source_rgba(*hexc("#141629")); c.stroke()
            c.rectangle(22, -12, 6, 12); fill(c, "#141629")
            blink = int(t * 4) % 2
            c.rectangle(-24, -16, 5, 20); fill(c, (1, 0.15, 0.3, 1 if blink else 0.3))
            text(c, "1%", 0, 50, 40, "#e5243f", font="DM Sans", bold=True)
        c.restore()
    if 5.0 < t < 6.3:
        burst(c, 760, 900, 170, "AUS!", k=back(seg(t, 5.0, 5.25)), rot=0.1)
    if t < 3.4:
        caption(c, t, [("TAG 1:", "#ffcf5c"), ("GESTRANDET.", None)], 0.6, y=420, size=110)
    elif t < 5.0:
        caption(c, t, [("SEIN EINZIGER GEGENSTAND:", None), ("EIN HANDY MIT 1 %", "#fe2c55")], 3.4, y=420, size=78)
    else:
        caption(c, t, [("…UND DANN", None), ("WAR ES AUS.", "#fe2c55")], 5.0, y=420, size=110)
    daycounter(c, "TAG 1")

# ---------- S3: sunset, fire fails (11.2 - 17.2) ----------
def s3(c, t):
    beach(c, t, [(0, "#3b2a6b"), (0.45, "#e0607e"), (0.62, "#ffb36b"), (1, "#ffd59a")], sun=(540, 1000, "#ffcf6b"),
          seacols=("#c45a7a", "#9a4870", "#6e3a66"))
    x, y = 470, 1290
    rub = 1.0 < t < 3.6
    a = math.sin(t * 28) if rub else 0
    sad = t > 3.6
    algo(c, x, y, 1.25, t, eyes=1, mouth="sad" if sad else ("o" if rub else "smile"), look=(0.3, 1) if rub else (0, 0.3),
         arms=(0.45 + 0.12 * a, 0.45 - 0.12 * a), squash=0.05 * a)
    # sticks
    if t > 0.6:
        c.save(); c.translate(x, y + 40)
        c.move_to(-90, 0); c.line_to(90, 20); c.set_line_width(14); c.set_source_rgba(*hexc("#6d4630")); c.stroke()
        c.move_to(-20 + a * 30, -60); c.line_to(10 + a * 30, 20); c.stroke()
        c.restore()
    # puff of smoke then nothing
    p = seg(t, 2.6, 3.6)
    if 0 < p < 1:
        for i in range(3):
            c.arc(x + 20 + i * 20, y - p * 160 - i * 40, 20 + p * 30, 0, 2 * math.pi); fill(c, (0.85, 0.85, 0.9, 0.6 * (1 - p)))
    if 3.6 < t < 4.8:
        burst(c, 760, 1000, 160, "PFFF…", col="#d9d9e6", tcol="#555a70", k=back(seg(t, 3.6, 3.85)), rot=0.12)
    if t > 4.2:
        c.set_source_rgba(0.02, 0.03, 0.1, 0.8 * ease(seg(t, 4.2, 6.0))); c.paint()
    if t < 3.6:
        caption(c, t, [("ERST MAL", None), ("FEUER MACHEN…", "#ffcf5c")], 0.2, y=420, size=110)
    else:
        caption(c, t, [("KEIN FEUER.", None), ("KEIN WASSER.", "#25f4ee")], 3.6, y=420, size=110)
    daycounter(c, "TAG 1")

# ---------- S4: night, mysterious light (17.2 - 23.2) ----------
STARS = [(random.uniform(0, W), random.uniform(0, 900), random.uniform(1.5, 4)) for _ in range(90)]
def s4(c, t, freeze=False):
    zoom = 1 + 0.55 * ease(seg(t, 3.0, 6.0))
    lx, ly = 230, 1040
    c.save(); c.translate(lx, ly); c.scale(zoom, zoom); c.translate(-lx, -ly)
    sky(c, [(0, "#03040c"), (0.6, "#0b1430"), (1, "#121b3a")])
    for sx, sy, r in STARS:
        c.arc(sx, sy, r, 0, 2 * math.pi); fill(c, (1, 1, 1, 0.4 + 0.4 * math.sin(t * 2 + sx)))
    c.arc(870, 780, 60, 0, 2 * math.pi); fill(c, "#f3efd2")
    sea(c, t, 1000, ["#0d1d3d", "#0b1834", "#08122a"], amp=10)
    li = seg(t, 1.8, 2.6)
    if li > 0:
        pul = 0.6 + 0.4 * math.sin(t * 7)
        glow(c, lx, ly, 220 * li, "#25f4ee", 0.7 * pul * li)
        c.arc(lx, ly, 22 * li, 0, 2 * math.pi); fill(c, (0.75, 1, 1, li))
        c.save(); c.translate(lx, ly + 60); c.scale(3, 0.4); glow(c, 0, 0, 80 * li, "#25f4ee", 0.4 * li); c.restore()
    rise = ease(seg(t, 2.2, 3.4))
    if rise > 0:
        c.save(); c.translate(lx, ly + 40 - 230 * rise)
        c.move_to(-60, 120); c.curve_to(-70, -40, -45, -150, 0, -160); c.curve_to(45, -150, 70, -40, 60, 120); c.close_path()
        fill(c, (0.01, 0.02, 0.05, 0.95))
        eye = 0.5 + 0.5 * math.sin(t * 9)
        for ex in (-20, 20):
            glow(c, ex, -100, 30, "#fe2c55", 0.8 * rise)
            c.arc(ex, -100, 7, 0, 2 * math.pi); fill(c, (1, 0.25, 0.35, rise))
        c.restore()
        sea(c, t, 1035, ["#0b1834"], amp=8, layers=1)
    c.move_to(0, 1210)
    for x in range(0, W + 41, 40): c.line_to(x, 1200 + math.sin(x / 200) * 25)
    c.line_to(W, H); c.line_to(0, H); c.close_path(); fill(c, "#4a4060")
    palm(c, 880, 1300, t, col="#163b2c", trunk="#3b2a2a")
    turned = t > 2.7
    jit = math.sin(t * 60) * 4 if not turned else 0
    algo(c, 600 + jit, 1290, 1.25, t, eyes=1.25 if turned else 1, mouth="o" if turned else "sad",
         look=(-1, -0.2) if turned else (0.4, 0.6), arms=(0.05, 0.05) if not turned else (0.35, 0.6))
    if turned:
        k = back(seg(t, 2.7, 3.0))
        c.save(); c.translate(600, 1020); c.scale(k, k); text(c, "!", 0, 0, 160, "#ffcf5c", outline=14); c.restore()
    c.restore()
    if not freeze:
        if t < 2.7:
            caption(c, t, [("NACHT 1.", None), ("ES WIRD KALT…", "#25f4ee")], 0.2, y=420, size=110)
        else:
            caption(c, t, [("ER IST", None), ("NICHT ALLEIN.", "#fe2c55")], 3.0, y=420, size=120) if t > 3.0 else caption(c, t, [("WAS LEUCHTET DA", None), ("IM WASSER?!", "#25f4ee")], 2.7, y=420, size=100)
        daycounter(c, "TAG 1")

# ---------- S5: cliffhanger freeze + subscribe (23.2 - 26) ----------
def s5(c, t):
    s4(c, 6.0, freeze=True)
    c.set_source_rgba(0, 0, 0, 0.55 * eout(seg(t, 0, 0.3))); c.paint()
    caption(c, t, [("WER", None), ("IST DAS?!", "#fe2c55")], 0.1, y=560, size=130)
    k = back(seg(t, 0.6, 1.0))
    if k > 0:
        pul = 1 + 0.05 * math.sin(t * 9)
        c.save(); c.translate(540, 1150); c.scale(k * pul, k * pul)
        rrect(c, -330, -80, 660, 160, 80); fill(c, "#fe2c55")
        text(c, "+ FOLGEN", 0, 38, 100, "#ffffff")
        c.restore()
        text(c, "Folg mir, um Tag 2 zu sehen", 540, 1340, 54, (1, 1, 1, clamp(k)), font="DM Sans", bold=True)
        text(c, "@youralgorythm", 540, 1420, 44, (0.15, 0.96, 0.93, clamp(k)), font="DM Sans", bold=True)

SCENES = [(0.0, 4.2, s1), (4.2, 11.2, s2), (11.2, 17.2, s3), (17.2, 23.2, s4), (23.2, 26.0, s5)]

SHAKE = [(0.9, 0.5, 14), (2.5, 0.5, 14), (3.2, 1.0, 26), (19.4, 0.6, 18), (20.2, 0.7, 10), (23.2, 0.6, 22)]
def frame(c, T):
    amp = (6 if T < 4.2 else 0)
    for t0, d, a in SHAKE:
        if t0 <= T < t0 + d: amp = max(amp, a * (1 - (T - t0) / d))
    c.save()
    if amp:
        c.translate(math.sin(T * 91) * amp, math.cos(T * 73) * amp); c.scale(1.03, 1.03); c.translate(-16, -29)
    _frame(c, T)
    c.restore()
    g = cairo.RadialGradient(540, 960, 500, 540, 960, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint()

def _frame(c, T):
    for a, b, fn in SCENES:
        if a <= T < b or (fn is s5 and T >= a):
            fn(c, T - a)
            if fn in (s3, s4):
                d = T - a
                if d < 0.15: c.set_source_rgba(0, 0, 0, 1 - d / 0.15); c.paint()
            if fn in (s2, s3):
                d = b - T
                if d < 0.15: c.set_source_rgba(0, 0, 0, 1 - d / 0.15); c.paint()
            break

def render(path, only=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    if only is not None:
        for T in only:
            frame(c, T); surf.write_to_png(f"{path}_{T:05.2f}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(c, i / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait(); assert p.returncode == 0

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render("out/i", only=[float(x) for x in sys.argv[2:]])
    else:
        render(sys.argv[2])

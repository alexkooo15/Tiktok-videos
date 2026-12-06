import cairo, math, random, subprocess, sys
import numpy as np

W, H, FPS = 1080, 1920, 30
DUR = 16.0
random.seed(4)

# ---------- helpers ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def ease(x): return x * x * (3 - 2 * x)
def eout(x): return 1 - (1 - x) ** 3
def back(x):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def hexc(h, a=1.0):
    if isinstance(h, tuple): return h if len(h) == 4 else (*h, a)
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def fill(c, col): c.set_source_rgba(*hexc(col) if isinstance(col, str) else col); c.fill()

def shadow(c, x, y, w, h, a=0.35):
    c.save(); c.translate(x, y); c.scale(w, h)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()

def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    rr, gg, bb, _ = hexc(col)
    g.add_color_stop_rgba(0, rr, gg, bb, a); g.add_color_stop_rgba(1, rr, gg, bb, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def text(c, s, x, y, size, col="#ffffff", font="Anton", bold=False, align="c", outline=0):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    e = c.text_extents(s)
    tx = x - e.x_advance / 2 if align == "c" else x
    c.move_to(tx, y); c.text_path(s)
    if outline:
        c.set_source_rgba(0, 0, 0, 0.85); c.set_line_width(outline); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
    c.set_source_rgba(*hexc(col)); c.fill()

def caption(c, t, lines, t0, col="#ffffff", y=300, size=92):
    k = eout(seg(t, t0, t0 + 0.3))
    if k <= 0: return
    c.save(); c.translate(540, y); s = lerp(0.6, 1, back(k)); c.scale(s, s); c.translate(-540, -y)
    for i, (ln, cl) in enumerate(lines):
        text(c, ln, 540, y + i * (size * 1.12), size, cl or col, outline=16)
    c.restore()

def chip(c, t, t0, label, x, y):
    k = back(seg(t, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.select_font_face("DM Sans", 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(46)
    w = c.text_extents(label).x_advance + 60
    rrect(c, -w / 2, -40, w, 80, 40)
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    g.add_color_stop_rgb(0, *hexc("#25f4ee")[:3]); g.add_color_stop_rgb(1, *hexc("#fe2c55")[:3])
    c.set_source(g); c.fill()
    text(c, label, 0, 16, 46, "#0b0d18", font="DM Sans", bold=True)
    c.restore()

# ---------- the character: stick figure ----------
def algo(c, x, y, s=1.0, t=0.0, eyes=1.0, mouth="smile", look=(0, 0), arms=(0.3, 0.3),
         squash=0.0, tilt=0.0, blush=True, legs=True):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s * (1 + squash * 0.15), s * (1 - squash * 0.15))
    INK = (0.97, 0.97, 1.0, 1)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if legs:
        shadow(c, 0, 225, 120, 20, 0.35)
        sw = math.sin(t * 8) * 6 if squash else 0
        for side in (-1, 1):
            c.move_to(0, 85); c.line_to(side * (50 + sw), 160); c.line_to(side * (58 + sw), 220)
            c.set_line_width(16); c.set_source_rgba(*INK); c.stroke()
            c.move_to(side * (58 + sw), 220); c.line_to(side * (88 + sw), 220); c.set_line_width(16); c.stroke()
    # body line (visible below shirt)
    c.move_to(0, -45); c.line_to(0, 90); c.set_line_width(16); c.set_source_rgba(*INK); c.stroke()
    # T-shirt
    SH = hexc("#25cfc9"); SH2 = hexc("#1aa8a3")
    c.move_to(-42, -50); c.line_to(42, -50); c.line_to(36, 72); c.line_to(-36, 72); c.close_path(); c.set_source_rgba(*SH); c.fill()
    c.move_to(-36, 60); c.line_to(36, 60); c.set_line_width(10); c.set_source_rgba(*SH2); c.stroke()
    # arms (0 down, 1 up) with elbow, short sleeves
    for side, a in ((-1, arms[0]), (1, arms[1])):
        ang = lerp(1.15, -1.1, a)
        sx, sy = side * 34, -38
        ex, ey = sx + side * math.cos(ang) * 66, sy + math.sin(ang) * 66
        ang2 = ang - 0.35 * a
        hx, hy = ex + side * math.cos(ang2) * 66, ey + math.sin(ang2) * 66
        c.move_to(sx, sy); c.line_to(ex, ey); c.line_to(hx, hy); c.set_line_width(14); c.set_source_rgba(*INK); c.stroke()
        c.move_to(sx, sy); c.line_to(sx + side * math.cos(ang) * 26, sy + math.sin(ang) * 26)
        c.set_line_width(30); c.set_source_rgba(*SH); c.stroke()
        c.arc(hx, hy, 11, 0, 2 * math.pi); c.set_source_rgba(*INK); c.fill()
    # neck
    c.move_to(0, -55); c.line_to(0, -45); c.set_line_width(16); c.set_source_rgba(*INK); c.stroke()
    # head
    c.arc(0, -120, 72, 0, 2 * math.pi); c.set_source_rgba(*INK); c.fill_preserve()
    c.set_line_width(5); c.set_source_rgba(0.08, 0.09, 0.16, 1); c.stroke()
    # hair
    c.save(); c.arc(0, -120, 75, 0, 2 * math.pi); c.clip()
    c.move_to(-80, -110)
    for px, py in [(-62, -150), (-45, -132), (-24, -160), (-4, -138), (16, -162), (36, -136), (56, -156), (80, -112)]:
        c.line_to(px, py)
    c.line_to(80, -205); c.line_to(-80, -205); c.close_path(); c.set_source_rgba(*hexc("#3b2a22")); c.fill()
    c.restore()
    for px, py in ((-35, -200), (5, -205), (45, -198)):
        c.move_to(px - 12, py + 22); c.line_to(px, py - 4); c.line_to(px + 12, py + 22); c.close_path(); c.set_source_rgba(*hexc("#3b2a22")); c.fill()
    DARK = (0.08, 0.09, 0.16, 1)
    lx, ly = look
    for ex in (-26, 26):
        if eyes > 0.08:
            c.save(); c.translate(ex + lx * 8, -132 + ly * 8); c.scale(1, eyes)
            c.arc(0, 0, 10, 0, 2 * math.pi); c.set_source_rgba(*DARK); c.fill(); c.restore()
        else:
            c.move_to(ex - 13, -130); c.curve_to(ex - 5, -122, ex + 5, -122, ex + 13, -130)
            c.set_line_width(6); c.set_source_rgba(*DARK); c.stroke()
    if blush:
        for bx in (-46, 46):
            c.save(); c.translate(bx, -105); c.scale(1.4, 1); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); fill(c, (1, 0.35, 0.5, 0.5))
    c.set_source_rgba(*DARK); c.set_line_width(6)
    if mouth == "smile":
        c.arc(0, -110, 22, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    elif mouth == "big":
        c.move_to(-26, -104); c.curve_to(-22, -66, 22, -66, 26, -104); c.close_path(); fill(c, DARK)
    elif mouth == "sad":
        c.arc_negative(0, -78, 20, -0.2 * math.pi, -0.8 * math.pi); c.stroke()
    elif mouth == "o":
        c.save(); c.translate(0, -92); c.scale(1, 1.2); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); fill(c, DARK)
    elif mouth == "sleep":
        c.move_to(-10, -92); c.line_to(10, -92); c.stroke()
    c.restore()

def sparkle(c, x, y, r, a, col="#ffffff"):
    if a <= 0: return
    c.save(); c.translate(x, y)
    c.move_to(0, -r); c.curve_to(r * .1, -r * .1, r * .1, -r * .1, r, 0); c.curve_to(r * .1, r * .1, r * .1, r * .1, 0, r)
    c.curve_to(-r * .1, r * .1, -r * .1, r * .1, -r, 0); c.curve_to(-r * .1, -r * .1, -r * .1, -r * .1, 0, -r)
    c.set_source_rgba(*hexc(col, a)); c.fill(); c.restore()

# ---------- scene 1: bedroom, sunrise alarm (0 - 4.6) ----------
SNOW = [(random.uniform(150, 930), random.uniform(0, 1), random.uniform(3, 8)) for _ in range(60)]
def scene1(c, t):
    sun = ease(seg(t, 1.1, 2.6))
    top = [lerp(a, b, sun) for a, b in zip(hexc("#0b1030")[:3], hexc("#3a2340")[:3])]
    bot = [lerp(a, b, sun) for a, b in zip(hexc("#151a3d")[:3], hexc("#7a3e3a")[:3])]
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.paint()
    # window
    rrect(c, 160, 560, 480, 560, 30); fill(c, "#2a2f5a")
    rrect(c, 185, 585, 430, 510, 18); fill(c, "#08091c")
    c.save(); rrect(c, 185, 585, 430, 510, 18); c.clip()
    c.arc(520, 680, 46, 0, 2 * math.pi); fill(c, "#f3efd2"); c.arc(540, 665, 40, 0, 2 * math.pi); fill(c, "#08091c")
    for sx, sy0, sr in SNOW:
        sy = 585 + ((sy0 + t * 0.12 * (sr / 5)) % 1) * 510
        c.arc(sx, sy, sr * 0.8, 0, 2 * math.pi); fill(c, (1, 1, 1, 0.8))
    c.restore()
    c.rectangle(398, 585, 8, 510); fill(c, "#2a2f5a"); c.rectangle(185, 836, 430, 8); fill(c, "#2a2f5a")
    # nightstand + lamp
    rrect(c, 770, 1330, 230, 260, 20); fill(c, "#4a2f4d")
    rrect(c, 790, 1420, 190, 12, 6); fill(c, "#2d1c30")
    glow(c, 885, 1250, lerp(60, 900, sun), "#ffb347", 0.75 * sun)
    c.arc(885, 1260, 78, math.pi, 2 * math.pi); c.line_to(963, 1330); c.line_to(807, 1330); c.close_path()
    fill(c, (lerp(0.35, 1.0, sun), lerp(0.3, 0.78, sun), lerp(0.35, 0.4, sun), 1))
    c.select_font_face("DM Sans", 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30)
    text(c, "06:00", 885, 1318, 30, "#1b1028" if sun > 0.4 else "#ffd27a", font="DM Sans", bold=True)
    # bed
    rrect(c, 90, 1440, 640, 70, 30); fill(c, "#5b3b6e")
    rrect(c, 70, 1300, 60, 330, 26); fill(c, "#6e4785")
    # character
    wake = seg(t, 2.5, 2.7); jump = seg(t, 3.0, 3.6)
    jy = -math.sin(math.pi * jump) * 260 if jump < 1 else 0
    if jump > 0:
        by = 1220 + jy
        algo(c, 400, by, 0.95, t, eyes=1, mouth="big", arms=(1, 1), squash=-0.35 * math.sin(math.pi * jump) + (0.3 * (1 - seg(t, 3.6, 3.8)) if t > 3.6 else 0), look=(0, -0.3))
    else:
        eyes = 0.0 if wake <= 0 else 1.0
        c.save(); c.rectangle(0, 0, W, 1440); c.clip()
        algo(c, 400, 1400, 0.95, t, legs=False, eyes=eyes, mouth="sleep" if eyes == 0 else "o", arms=(0, 0), tilt=-0.12, look=(1, -0.2))
        c.restore()
        # blanket
        c.move_to(110, 1380); c.curve_to(250, 1330, 520, 1340, 720, 1370); c.line_to(720, 1470); c.line_to(110, 1470); c.close_path()
        fill(c, "#c94a72"); c.move_to(110, 1395); c.curve_to(250, 1350, 520, 1360, 720, 1390); c.set_line_width(10); c.set_source_rgba(1, 1, 1, 0.25); c.stroke()
        if wake <= 0:
            for i in range(3):
                ph = (t * 0.7 + i / 3) % 1
                text(c, "z", 520 + ph * 90 + i * 10, 1150 - ph * 220, 50 + i * 14, (1, 1, 1, 1 - ph), font="Anton")
    if t < 3.0:
        caption(c, t, [("POV: 6 UHR.", None), ("DRAUSSEN STOCKDUNKEL", "#25f4ee")], 0.1)
    else:
        caption(c, t, [("DEIN WECKER MACHT", None), ("SONNENAUFGANG", "#ffb347")], 3.0)
    chip(c, t, 1.6, "#1 Lichtwecker", 760, 1700)

# ---------- scene 2: sofa crumbs + mini vacuum (4.6 - 9.4) ----------
CR = [(random.uniform(260, 820), random.uniform(1240, 1330), random.uniform(7, 13), random.random()) for _ in range(34)]
def scene2(c, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#1d2a4a")[:3]); g.add_color_stop_rgb(1, *hexc("#2b2450")[:3])
    c.set_source(g); c.paint()
    # picture frame + plant
    rrect(c, 690, 560, 220, 170, 12); fill(c, "#ffcf5c"); rrect(c, 705, 575, 190, 140, 8); fill(c, "#25a6a1")
    c.move_to(705, 715); c.line_to(770, 640); c.line_to(820, 690); c.line_to(850, 660); c.line_to(895, 715); c.close_path(); fill(c, "#0f6e6a")
    # sofa
    rrect(c, 120, 1000, 840, 300, 70); fill(c, "#b9467a")
    rrect(c, 70, 1150, 150, 300, 60); fill(c, "#a23a6a"); rrect(c, 860, 1150, 150, 300, 60); fill(c, "#a23a6a")
    rrect(c, 170, 1250, 740, 180, 40); fill(c, "#d65a8f")
    rrect(c, 150, 1420, 780, 60, 24); fill(c, "#8f2f5c")
    shadow(c, 540, 1500, 470, 40, 0.4)
    # vacuum arrival
    arr = eout(seg(t, 1.5, 2.0))
    suck = seg(t, 2.1, 3.4)
    holding = arr >= 1
    # character
    bob = math.sin(t * 8) * 6 if t < 1.5 else 0
    mood_mouth = "sad" if 0.9 < t < 2.0 else ("big" if t > 3.4 else "o" if holding else "smile")
    algo(c, 420, 1080 + bob, 1.0, t, eyes=1, mouth=mood_mouth, arms=(0.55 if t < 1.5 else 0.2, 0.75 if holding else 0.55),
         look=(1, 0.8) if 0.9 < t < 3.4 else (0, 0), squash=0.1 * math.sin(t * 8) if t < 1.5 else 0)
    # chips in hand (first part)
    if t < 1.5:
        hx, hy = 330, 1000 + bob
        c.save(); c.translate(hx, hy); c.rotate(-0.3); rrect(c, -40, -60, 80, 110, 12); fill(c, "#ffcf5c")
        text(c, "C", 0, 15, 50, "#c81e43"); c.restore()
    # crumbs
    for i, (cx, cy, cr, d) in enumerate(CR):
        appear = seg(t, 0.2 + d * 0.8, 0.4 + d * 0.8)
        if appear <= 0: continue
        fx, fy = cx, cy
        if t < 1.3:
            fy = lerp(1050, cy, eout(appear))
        k = ease(seg(t, 2.1 + d * 0.8, 2.6 + d * 0.8))
        nx, ny = 640, 1140
        x = lerp(fx, nx, k); y = lerp(fy, ny, k) - math.sin(math.pi * k) * 60
        r = cr * (1 - k)
        if r > 0.5:
            c.arc(x, y, r, 0, 2 * math.pi); fill(c, "#ffcf5c" if i % 2 else "#f0a93b")
    # vacuum
    if arr > 0:
        vx = lerp(1250, 560, arr); vy = 1010
        c.save(); c.translate(vx, vy); c.rotate(0.55 + (math.sin(t * 40) * 0.03 if 0 < suck < 1 else 0))
        rrect(c, -45, -170, 90, 210, 40)
        gg = cairo.LinearGradient(-45, 0, 45, 0); gg.add_color_stop_rgb(0, *hexc("#25f4ee")[:3]); gg.add_color_stop_rgb(1, *hexc("#fe2c55")[:3])
        c.set_source(gg); c.fill()
        rrect(c, -28, -140, 56, 70, 18); fill(c, (0, 0, 0, 0.35))
        c.move_to(-30, 40); c.line_to(30, 40); c.line_to(14, 150); c.line_to(-14, 150); c.close_path(); fill(c, "#eef1fa")
        c.restore()
        if 0 < suck < 1:
            for k in range(5):
                ph = (t * 3 + k / 5) % 1
                c.arc(640, 1140, lerp(110, 10, ph), 0, 2 * math.pi); c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.35 * ph); c.stroke()
    if t > 3.4:
        for i, (sx, sy) in enumerate([(300, 1290), (560, 1270), (800, 1300), (680, 1210)]):
            a = math.sin(math.pi * seg(t, 3.4 + i * 0.12, 4.2 + i * 0.12))
            sparkle(c, sx, sy, 34, a)
    if t < 1.9:
        caption(c, t, [("KRÜMEL", None), ("ÜBERALL?", "#ffcf5c")], 0.4, size=110)
    else:
        caption(c, t, [("10 SEKUNDEN.", None), ("SAUBER.", "#25f4ee")], 2.0, size=110)
    chip(c, t, 1.9, "#2 Mini-Akkusauger", 540, 1680)

# ---------- scene 3: chips bag + sealer (9.4 - 13.4) ----------
def scene3(c, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#16323a")[:3]); g.add_color_stop_rgb(1, *hexc("#1d2340")[:3])
    c.set_source(g); c.paint()
    # tiles
    for yy in range(500, 1300, 110):
        c.move_to(0, yy); c.line_to(W, yy); c.set_line_width(2); c.set_source_rgba(1, 1, 1, 0.05); c.stroke()
    # table
    rrect(c, 40, 1380, 1000, 60, 20); fill(c, "#8a5a3c"); c.rectangle(90, 1440, 40, 300); fill(c, "#6d4630"); c.rectangle(950, 1440, 40, 300); fill(c, "#6d4630")
    # bag
    seal = ease(seg(t, 1.2, 2.3))
    bx, by = 720, 1100
    c.save(); c.translate(bx, by)
    shadow(c, 0, 280, 190, 24, 0.4)
    open_gap = 40 * (1 - seal)
    c.move_to(-150, -170); c.line_to(-175, 270); c.line_to(175, 270); c.line_to(150, -170); c.close_path(); fill(c, "#fe2c55")
    c.move_to(-150, -170); c.line_to(-160, -240 - open_gap); c.line_to(160, -240 + open_gap * 0.3); c.line_to(150, -170); c.close_path(); fill(c, "#e0244a")
    text(c, "CHIPS", 0, 70, 96, "#ffffff")
    c.arc(0, 150, 46, 0, 2 * math.pi); fill(c, "#ffcf5c")
    if seal > 0:
        c.rectangle(-160, -232, 320 * seal, 14); fill(c, "#25f4ee")
        glow(c, -160 + 320 * seal, -225, 70, "#25f4ee", 0.6 * (1 - seg(t, 2.3, 2.6)))
    c.restore()
    # sealer device
    sx = lerp(-200, 1300, ease(seg(t, 1.0, 2.6))) if t < 2.6 else 1400
    if -200 < sx < 1300:
        c.save(); c.translate(sx if t < 1.2 else lerp(560, 880, seal) if t < 2.3 else lerp(880, 1300, ease(seg(t, 2.3, 2.6))), by - 235)
        rrect(c, -80, -45, 160, 90, 40); fill(c, "#eef1fa"); rrect(c, -60, -10, 120, 20, 10); fill(c, "#25f4ee")
        c.restore()
    # character
    happy = t > 2.4
    hop = math.sin(math.pi * seg(t, 2.4, 2.9)) * 120
    algo(c, 300, 1150 - hop, 1.0, t, eyes=1 if not (1.95 < t < 2.05) else 0.1, mouth="big" if happy else "sad",
         arms=(0.2, 1 if happy else 0.15), look=(1, -0.6) if not happy else (0.3, 0), tilt=0.06 if not happy else 0)
    if happy:
        for i, (px, py) in enumerate([(600, 820), (860, 780), (900, 960), (560, 980)]):
            sparkle(c, px, py, 36, math.sin(math.pi * seg(t, 2.4 + i * 0.1, 3.3 + i * 0.1)), "#ffcf5c")
    if t < 1.2:
        caption(c, t, [("CHIPS SCHON", None), ("WIEDER LABBRIG?", "#ffcf5c")], 0.15)
    else:
        caption(c, t, [("ZUGESCHWEISST.", None), ("BLEIBT KNUSPRIG.", "#25f4ee")], 1.2)
    chip(c, t, 1.3, "#3 Mini-Tütenschweißer", 540, 1680)

# ---------- scene 4: CTA (13.4 - 16) ----------
def scene4(c, t):
    g = cairo.RadialGradient(540, 900, 50, 540, 900, 1200); g.add_color_stop_rgb(0, *hexc("#232a55")[:3]); g.add_color_stop_rgb(1, *hexc("#07080f")[:3])
    c.set_source(g); c.paint()
    for i in range(14):
        ang = i / 14 * 2 * math.pi + t * 0.4
        c.move_to(540, 1050); c.arc(540, 1050, 1400, ang, ang + 0.12); c.close_path(); c.set_source_rgba(1, 1, 1, 0.035); c.fill()
    b = abs(math.sin(t * 5)) * 40
    algo(c, 540, 1180 - b, 1.2, t, eyes=1, mouth="big", arms=(1, 0.5 + 0.5 * math.sin(t * 10)), squash=0.15 * math.cos(t * 10))
    # sign
    k = back(seg(t, 0.1, 0.5))
    c.save(); c.translate(540, 760); c.scale(k, k); c.rotate(math.sin(t * 3) * 0.04)
    rrect(c, -330, -110, 660, 220, 40); fill(c, "#ffffff")
    text(c, "1 · 2 · 3 ?", 0, 50, 150, "#fe2c55")
    c.restore()
    caption(c, t, [("WELCHES", None), ("HOLST DU DIR?", "#25f4ee")], 0.0, y=330, size=100)
    k2 = eout(seg(t, 0.6, 1.0))
    if k2 > 0:
        c.save(); c.translate(0, (1 - k2) * 40)
        text(c, "Schreib's in die Kommentare", 540, 1520, 52, (1, 1, 1, k2), font="DM Sans", bold=True)
        text(c, "Folgen für täglich neue Funde", 540, 1600, 44, (0.15, 0.96, 0.93, k2), font="DM Sans", bold=True)
        c.restore()

SCENES = [(0.0, 4.6, scene1), (4.6, 9.4, scene2), (9.4, 13.4, scene3), (13.4, 16.0, scene4)]

def frame(c, T):
    for a, b, fn in SCENES:
        if a <= T < b or (fn is scene4 and T >= a):
            fn(c, T - a)
            # quick dip between scenes
            d = min(T - a, b - T) if fn is not scene1 else b - T
            if fn is scene4: d = T - a
            if d < 0.12:
                c.set_source_rgba(0, 0, 0, 1 - d / 0.12); c.paint()
            break

def render(path, only=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    if only is not None:
        for T in only:
            frame(c, T); surf.write_to_png(f"{path}_{T:05.2f}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(c, i / FPS)
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    assert p.returncode == 0

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render("out/f", only=[float(x) for x in sys.argv[2:]])
    else:
        render(sys.argv[2])

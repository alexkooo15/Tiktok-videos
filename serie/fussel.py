import sys, math, random
from islelib import Ep, render
from film import (burst, W, H, clamp, seg, ease, eout, back, lerp, hexc, rrect, fill, shadow, text, algo, sparkle, LINE)
from produkt1 import namepill, pill
import soundlib as S

ep = Ep("p4", [
 (["STOPP!", "WIRF", "DIESEN", "PULLI", "NICHT", "WEG!"], (0, 4, 5), 0),
 (["EINMAL", "HIERMIT", "DRÜBER,", "UND", "…"], (1,), 0.15),
 (["WIE", "NEU!", "ALLE", "FUSSELN", "WEG,", "IN", "SEKUNDEN."], (0, 1, 6), 1.6),
 (["DAS", "IST", "DER", "FUSSELRASIERER", "VON", "PHILIPS.", "ÜBER", "160.000", "BEWERTUNGEN", "AUF", "AMAZON,", "IM", "SCHNITT", "4,6", "STERNE."], (3, 5, 7, 13), 0.3),
 (["KLAPPT", "BEI", "PULLIS,", "JACKEN,", "MÜTZEN", "UND", "SCHALS."], (2, 3, 4, 6), 0.2),
 (["UND", "DAS", "GANZE", "FÜR", "UNTER", "ZEHN", "EURO."], (4, 5, 6), 0.2),
 (["DEN", "LINK", "FINDEST", "DU", "IN", "MEINER", "BIO.", "UND", "FOLG", "MIR", "FÜR", "DAS", "NÄCHSTE", "GADGET,", "VON", "DEM", "DU", "NICHT", "WUSSTEST,", "DASS", "DU", "ES", "BRAUCHST!"], (1, 6, 8, 9, 13, 22), 0.3),
], tail=2.4, start=0.15)
s, E = ep.S, ep.E

SH0, SH1 = E(1) - 0.4, s(2) + 0.25          # shaving window
ROWS = 5
rng = random.Random(7)
PILLS = []
for _ in range(150):
    px, py = rng.uniform(-215, 215), rng.uniform(-150, 250)
    row = min(ROWS - 1, int((py + 170) / (440 / ROWS)))
    fr = (px + 240) / 480
    if row % 2: fr = 1 - fr
    PILLS.append((px, py, rng.uniform(9, 16), (row + fr) / ROWS, rng.random()))
for _ in range(0):  # sleeves
    side = rng.choice((-1, 1)); px = side * rng.uniform(260, 330); py = rng.uniform(-110, 200)
    PILLS.append((px, py, rng.uniform(8, 14), 1.0, rng.random()))

def progress(T): return ease(seg(T, SH0, SH1))

def shaver_pos(u):
    r = min(ROWS - 1, int(u * ROWS)); fr = u * ROWS - r
    if r % 2: fr = 1 - fr
    return lerp(-240, 240, fr), -150 + r * (420 / (ROWS - 1))

def room(c):
    c.set_source_rgba(*hexc("#f1e6d6")); c.paint()
    for x in range(0, W, 120):
        c.rectangle(x, 0, 60, 1400); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    c.rectangle(0, 1400, W, 60); fill(c, "#b9895d")
    c.rectangle(0, 1460, W, H - 1460); fill(c, "#d8d4cb")
    c.move_to(0, 1400); c.line_to(W, 1400); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()

def sweater_path(c):
    c.move_to(-90, -230); c.curve_to(-40, -190, 40, -190, 90, -230)
    c.line_to(250, -190); c.line_to(360, 200); c.line_to(250, 230); c.line_to(230, -40)
    c.line_to(235, 290); c.line_to(-235, 290); c.line_to(-230, -40)
    c.line_to(-250, 230); c.line_to(-360, 200); c.line_to(-250, -190); c.close_path()

def sweater(c, x, y, sc, T, u, clean_all=False):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    shadow(c, 0, 300, 300, 20, 0.25)
    sweater_path(c); c.set_source_rgba(*hexc("#c8423b")); c.fill_preserve()
    c.save(); c.clip()
    for xx in range(-380, 380, 36):  # knit pattern
        for yy in range(-240, 300, 30):
            c.move_to(xx, yy); c.line_to(xx + 10, yy + 14); c.line_to(xx + 20, yy)
            c.set_line_width(3); c.set_source_rgba(1, 1, 1, 0.12); c.stroke()
    # cleaned stripe glow
    c.restore()
    sweater_path(c); c.set_line_width(8); c.set_source_rgba(*LINE); c.stroke()
    for yy in (270, 282):
        c.move_to(-230, yy); c.line_to(230, yy); c.set_line_width(3); c.set_source_rgba(0, 0, 0, 0.25); c.stroke()
    c.move_to(-60, -205); c.curve_to(-25, -175, 25, -175, 60, -205); c.set_line_width(5); c.set_source_rgba(0, 0, 0, 0.3); c.stroke()
    for px, py, r, p, ph in PILLS:
        if clean_all or p < u - 0.02: continue
        wob = math.sin(T * 3 + ph * 6) * 1.2
        c.arc(px, py + wob, r, 0, 6.3); c.set_source_rgba(*hexc("#e7b9b4")); c.fill_preserve()
        c.set_line_width(2.5); c.set_source_rgba(0.45, 0.2, 0.2, 0.8); c.stroke()
        for k in range(3):
            a = ph * 6 + k * 2.1
            c.move_to(px + math.cos(a) * r, py + math.sin(a) * r); c.line_to(px + math.cos(a) * (r + 7), py + math.sin(a) * (r + 7))
            c.set_line_width(2); c.stroke()
    c.restore()

def shaver(c, x, y, sc, T, fillv, buzz=0.0, rot=0.0):
    c.save(); c.translate(x + math.sin(T * 120) * 3 * buzz, y + math.cos(T * 110) * 3 * buzz); c.rotate(rot); c.scale(sc, sc)
    # body (above head)
    rrect(c, -62, -300, 124, 240, 50); c.set_source_rgba(*hexc("#7fd3ea")); c.fill_preserve()
    c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    rrect(c, -40, -270, 80, 110, 28); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    h = 100 * clamp(fillv)
    if h > 0:
        c.save(); rrect(c, -40, -270, 80, 110, 28); c.clip()
        c.rectangle(-40, -160 - h, 80, h); fill(c, "#e7b9b4")
        for k in range(int(12 * fillv)):
            c.arc(-25 + (k * 17) % 55, -170 - (k * 13) % max(1, int(h)), 6, 0, 6.3); c.set_source_rgba(0.6, 0.3, 0.3, 0.6); c.fill()
        c.restore()
    rrect(c, -40, -270, 80, 110, 28); c.set_line_width(4); c.set_source_rgba(*LINE); c.stroke()
    c.arc(0, -105, 14, 0, 6.3); fill(c, "#ffffff"); c.arc(0, -105, 14, 0, 6.3); c.set_line_width(4); c.set_source_rgba(*LINE); c.stroke()
    # head
    c.arc(0, -20, 78, 0, 6.3); c.set_source_rgba(*hexc("#f3f6f8")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    c.arc(0, -20, 58, 0, 6.3); c.set_source_rgba(*hexc("#c9d1d8")); c.fill()
    for k in range(40):
        a = k * 2.399; r = 8 * math.sqrt(k)
        c.arc(r * math.cos(a), -20 + r * math.sin(a), 3.5, 0, 6.3); c.set_source_rgba(*hexc("#5a6470")); c.fill()
    c.restore()

def stars(c, x, y, rating, size):
    for i in range(5):
        cx = x + (i - 2) * size * 1.15
        f = clamp(rating - i)
        c.save(); c.translate(cx, y)
        def star():
            for k in range(10):
                r = size / 2 if k % 2 == 0 else size / 4.5
                a = -math.pi / 2 + k * math.pi / 5
                (c.move_to if k == 0 else c.line_to)(r * math.cos(a), r * math.sin(a))
            c.close_path()
        star(); c.set_source_rgba(*hexc("#e0e0e0")); c.fill()
        if f > 0:
            c.save(); c.rectangle(-size / 2, -size / 2, size * f, size); c.clip(); star(); c.set_source_rgba(*hexc("#ff9a00")); c.fill(); c.restore()
        star(); c.set_line_width(3); c.set_source_rgba(*LINE); c.stroke()
        c.restore()

def ratingcard(c, T, t0):
    k = back(seg(T, t0, t0 + 0.4))
    if k <= 0: return
    c.save(); c.translate(540, 1000); c.scale(k, k); c.rotate(-0.015)
    rrect(c, -400, -260, 800, 520, 40); fill(c, "#ffffff")
    rrect(c, -400, -260, 800, 520, 40); c.set_line_width(8); c.set_source_rgba(*LINE); c.stroke()
    r = lerp(0, 4.6, eout(seg(T, t0 + 0.3, t0 + 1.5)))
    text(c, f"{r:.1f}".replace(".", ","), 0, -60, 170, "#16161a", font="Archivo Black")
    stars(c, 0, 40, r, 90)
    n = int(lerp(0, 161057, eout(seg(T, t0 + 0.6, t0 + 2.6))))
    text(c, f"{n:,}".replace(",", ".") + " Bewertungen", 0, 150, 52, "#16161a", font="DM Sans", bold=True)
    text(c, "laut Amazon · Stand 06.12.2026", 0, 215, 34, "#8a8d94", font="DM Sans")
    c.restore()

def check(c, x, y, k):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.arc(0, 0, 32, 0, 6.3); fill(c, "#2bbf4a")
    c.move_to(-14, 0); c.line_to(-4, 11); c.line_to(16, -12); c.set_line_width(8); c.set_source_rgba(1, 1, 1, 1); c.stroke()
    c.restore()

def frame(c, T):
    sh = 0
    if 0.15 <= T < 0.6: sh = 16 * (1 - (T - 0.15) / 0.45)
    if s(2) <= T < s(2) + 0.4: sh = 12 * (1 - (T - s(2)) / 0.4)
    z = 1.0
    if T < s(1): z = 1 + 0.25 * ease(seg(T, 0.6, s(1)))          # push into pills
    c.save(); c.translate(600, 1000); c.scale(z, z); c.translate(-600, -1000)
    if sh: c.translate(math.sin(T * 97) * sh, math.cos(T * 71) * sh)
    room(c)
    u = progress(T)
    shaving = SH0 <= T < SH1 + 0.1
    if T < s(3):
        sweater(c, 610, 1050, 1.05, T, u)
        # Strichi
        if T < s(1): m, a = "sad", (0.3, 1.0)
        elif T < s(2): m, a = "o", (0.3, 0.45)
        else: m, a = "big", (1, 1)
        jump = abs(math.sin((T - s(2)) * 6)) * 80 if s(2) < T < s(2) + 1.2 else 0
        algo(c, 130, 1260 - jump, 1.1, T, mouth=m, arms=a, look=(1, 0.2))
        # shaver
        if T >= s(1):
            fx, fy = shaver_pos(u)
            ent = eout(seg(T, s(1), s(1) + 0.5))
            if T < SH0: x, y = lerp(1250, 610 + fx * 1.05, ent), 1050 + (-150) * 1.05 - 40 * (1 - ent)
            elif T < SH1 + 0.1: x, y = 610 + fx * 1.05, 1050 + fy * 1.05
            else:
                lift = eout(seg(T, SH1 + 0.1, SH1 + 0.6))
                x, y = lerp(610 + 240 * 1.05, 900, lift), lerp(1050 + 270 * 1.05, 760, lift)
            removed = sum(1 for p in PILLS if p[3] < u - 0.02) / len(PILLS)
            shaver(c, x, y, 0.9, T, removed * 1.2, buzz=1 if shaving else 0, rot=-0.15 if T > SH1 else 0)
        if T < s(1):
            burst(c, 860, 690, 130, "IGITT!", col="#ffffff", tcol="#c8423b", k=back(seg(T, 0.5, 0.8)), rot=0.1)
        if s(2) <= T < s(3):
            burst(c, 830, 690, 150, "WIE NEU!", col="#2bbf4a", tcol="#ffffff", k=back(seg(T, s(2), s(2) + 0.3)), rot=-0.1, size=56)
            for i, (sx, sy) in enumerate(((450, 930), (720, 960), (560, 1180), (780, 1230), (380, 1200))):
                sparkle(c, sx, sy, 38, math.sin(math.pi * seg(T, s(2) + i * 0.12, s(2) + 1.1 + i * 0.12)), "#ffffff")
    elif T < s(4):
        # rating
        sweater(c, 610, 1050, 1.05, T, 1, clean_all=True)
        c.set_source_rgba(0.97, 0.95, 0.9, 0.85 * eout(seg(T, s(3), s(3) + 0.3))); c.paint()
        namepill(c, T, s(3) + 0.1, "Philips Fusselrasierer")
        ratingcard(c, T, s(3) + 1.6)
        if T < s(3) + 1.8:
            k = back(seg(T, s(3), s(3) + 0.4))
            shaver(c, 540, 1150, 1.4 * k, T, 0.9, rot=math.sin(T * 2) * 0.08)
    elif T < s(5):
        sweater(c, 610, 1100, 0.75, T, 1, clean_all=True)
        shaver(c, 900, 1150, 0.7, T, 0.9, rot=0.2)
        algo(c, 150, 1260, 1.1, T, mouth="big", arms=(0.3, 1.0), look=(1, 0))
        items = ["Pullis", "Jacken", "Mützen", "Schals"]
        per = ep.lens[4] / 4
        for i, it in enumerate(items):
            t0 = s(4) + 0.3 + i * per * 0.8
            k = back(seg(T, t0, t0 + 0.3))
            if k <= 0: continue
            c.save(); c.translate(560, 560 + i * 105); c.scale(k, k)
            rrect(c, -230, -42, 460, 84, 42); fill(c, "#ffffff")
            rrect(c, -230, -42, 460, 84, 42); c.set_line_width(5); c.set_source_rgba(*LINE); c.stroke()
            text(c, it, 30, 18, 52, "#16161a", font="Archivo Black")
            check(c, -175, 0, 0.9)
            c.restore()
    elif T < s(6):
        shaver(c, 190, 1380, 0.85, T, 0.9, rot=-0.15)
        algo(c, 160, 1270, 1.0, T, mouth="o", arms=(0.3, 1.0), look=(1, -0.2)) if False else None
        k = back(seg(T, s(5) + ep.lens[5] * 0.5, s(5) + ep.lens[5] * 0.5 + 0.35))
        if k > 0:
            c.save(); c.translate(640, 900); c.scale(k, k); c.rotate(-0.08)
            c.move_to(-300, -130); c.line_to(250, -130); c.line_to(340, 0); c.line_to(250, 130); c.line_to(-300, 130); c.close_path()
            c.set_source_rgba(*hexc("#ffc21a")); c.fill_preserve(); c.set_line_width(9); c.set_source_rgba(*LINE); c.stroke()
            c.arc(240, 0, 20, 0, 6.3); fill(c, "#f1e6d6")
            text(c, "UNTER", -30, -40, 60, "#16161a", font="Archivo Black")
            text(c, "10 €", -30, 85, 140, "#c8423b", font="Archivo Black")
            c.restore()
            text(c, "Preis laut Amazon, Stand 06.12.2026", 540, 1085, 34, "#55585f", font="DM Sans")
        algo(c, 860, 1330, 0.9, T, mouth="big", arms=(1, 1), look=(-1, 0))
    else:
        sweater(c, 610, 1050, 1.05, T, 1, clean_all=True)
    c.restore()

    if T >= s(6) - 0.1:
        c.set_source_rgba(0, 0, 0, 0.62 * eout(seg(T, s(6) - 0.1, s(6) + 0.3))); c.paint()
        k = back(seg(T, s(6), s(6) + 0.4))
        if k > 0:
            c.save(); c.translate(540, 900); c.scale(k, k)
            rrect(c, -330, -85, 660, 170, 85); fill(c, "#ffffff")
            text(c, "LINK IN BIO", 0, 34, 84, "#fe2c55", font="Archivo Black"); c.restore()
            b = abs(math.sin(T * 6)) * 30
            c.save(); c.translate(540, 720 - b); c.rotate(-math.pi / 2)
            c.move_to(-90, -22); c.line_to(20, -22); c.line_to(20, -60); c.line_to(100, 0); c.line_to(20, 60); c.line_to(20, 22); c.line_to(-90, 22); c.close_path()
            c.set_source_rgba(*hexc("#ffc21a")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke(); c.restore()
        t2 = s(6) + ep.lens[6] * 0.3
        if T > t2:
            k2 = back(seg(T, t2, t2 + 0.4)); pul = 1 + 0.05 * math.sin(T * 9)
            c.save(); c.translate(540, 1200); c.scale(k2 * pul, k2 * pul)
            rrect(c, -300, -75, 600, 150, 75); fill(c, "#fe2c55"); text(c, "+ FOLGEN", 0, 34, 92, "#ffffff"); c.restore()
            text(c, "Gadgets, von denen du nicht", 540, 1370, 50, (1, 1, 1, clamp(k2)), font="DM Sans", bold=True)
            text(c, "wusstest, dass du sie brauchst", 540, 1435, 50, (1, 1, 1, clamp(k2)), font="DM Sans", bold=True)
    ep.subtitles(c, T, y=400)
    rrect(c, 820, 210, 210, 56, 28); fill(c, (0.1, 0.1, 0.12, 0.75))
    text(c, "WERBUNG", 925, 248, 34, "#ffffff", font="DM Sans", bold=True)

def sound(path):
    m = S.Mix(ep.dur)
    S.beat(m, 0.0, s(6) + ep.lens[6] + 1.0, 0.45, bpm=118)
    S.hit(m, 0.15, 1.0); S.whoosh(m, 0.05); S.boing(m, 0.55)
    S.whoosh(m, s(1), 0.7); S.riser(m, SH0 - 0.6, 0.6, 0.4)
    # buzzing motor + pops while shaving
    import numpy as np
    n = int((SH1 - SH0 + 0.1) * S.SR); t = np.arange(n) / S.SR
    buzz = (np.sign(np.sin(2 * np.pi * 147 * t)) * 0.5 + np.sin(2 * np.pi * 294 * t) * 0.3) * np.minimum(1, t / 0.05) * np.minimum(1, (n / S.SR - t) / 0.08)
    m.add(S.lp(buzz, 1800), SH0, 0.35)
    for i in range(24): S.pop(m, SH0 + 0.1 + i * (SH1 - SH0) / 24, 0.06)
    S.hit(m, s(2), 0.9); S.win(m, s(2) + 0.1, 0.3); S.sparkle(m, s(2) + 0.3); S.boing(m, s(2) + 0.4)
    S.whoosh(m, s(3), 0.7); S.pop(m, s(3) + 0.1, 0.3)
    S.whoosh(m, s(3) + 1.5, 0.6); S.ticks(m, s(3) + 1.9, s(3) + 3.9, 0.25, start_gap=0.12, min_gap=0.05); S.sparkle(m, s(3) + 4.0, 0.2)
    per = ep.lens[4] / 4
    for i in range(4): S.pop(m, s(4) + 0.3 + i * per * 0.8, 0.3)
    S.hit(m, s(5) + ep.lens[5] * 0.5, 0.9); S.win(m, s(5) + ep.lens[5] * 0.5 + 0.1, 0.3)
    S.whoosh(m, s(6) - 0.1, 0.8); S.pop(m, s(6) + 0.1, 0.3); S.pop(m, s(6) + ep.lens[6] * 0.3, 0.35); S.endpad(m, s(6) + 0.5, 0.1)
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/f")
    else:
        render(frame, ep.dur, "out/f_v.mp4"); sound("out/f.wav")
        S.finish(ep, "out/f.wav", "out/f_v.mp4", "out/Strichi testet Fusselrasierer.mp4")
        print("dur", ep.dur)

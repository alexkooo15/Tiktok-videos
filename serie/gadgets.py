"""Gadget-Videos: gemeinsamer Ablauf + 5 Produkte.  python3 gadgets.py <key> stills t.. | full"""
import sys, math, random
import numpy as np
from islelib import Ep, render
from film import (burst, W, H, clamp, seg, ease, eout, back, lerp, hexc, rrect, fill, shadow, text, algo, sparkle, LINE)
from produkt1 import namepill
from fussel import room, stars, check
import soundlib as S

END = (["DEN", "LINK", "FINDEST", "DU", "IN", "MEINER", "BIO.", "UND", "FOLG", "MIR", "FÜR", "DAS", "NÄCHSTE", "GADGET,", "VON", "DEM",
        "DU", "NICHT", "WUSSTEST,", "DASS", "DU", "ES", "BRAUCHST!"], (1, 6, 8, 9, 13, 22), 0.3)

def rating_words(art, name, brand, num, rating):
    return (["DAS", "IST", art] + name + ["VON", brand + ".", "ÜBER", num, "BEWERTUNGEN", "AUF", "AMAZON,", "IM", "SCHNITT", rating, "STERNE."])

def rhl(words, rating):
    return tuple(i for i, w in enumerate(words) if w.endswith(".") and i < len(words) - 9 or w in (rating,) or w[:1].isdigit())

# ---------------------------------------------------------------- products
P = {}

def product(key, **kw):
    P[key] = kw

def strichi(c, x, y, T, mouth="smile", arms=(0.3, 0.3), look=(0, 0), jump=0.0, sc=1.1, shiver=0.0):
    algo(c, x + math.sin(T * 60) * shiver * 6, y - jump, sc, T, mouth=mouth, arms=arms, look=look)

def hand(x, y, sc=1.1): return x + sc * 100, y - sc * 45

def desk(c, wall="#eef2f6"):
    c.set_source_rgba(*hexc(wall)); c.paint()
    for x in range(0, W, 140):
        c.rectangle(x, 0, 70, 1400); c.set_source_rgba(1, 1, 1, 0.3); c.fill()
    c.rectangle(0, 1400, W, 60); fill(c, "#b9895d")
    c.rectangle(0, 1460, W, H - 1460); fill(c, "#d8d4cb")
    c.move_to(0, 1400); c.line_to(W, 1400); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()

# ---------- 1 WOLFBOX air duster
def duster(c, x, y, sc, T, on=False, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    if on: c.translate(math.sin(T * 130) * 2.5, math.cos(T * 120) * 2.5)
    rrect(c, -40, -20, 80, 210, 26); c.set_source_rgba(*hexc("#22242b")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    for k in range(5):
        c.move_to(-25, 40 + k * 28); c.line_to(25, 40 + k * 28); c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.12); c.stroke()
    rrect(c, -42, 165, 84, 22, 8); fill(c, "#f07a1a")
    rrect(c, -70, -110, 190, 110, 50); c.set_source_rgba(*hexc("#2b2e36")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    for k in range(4):
        c.move_to(-20 + k * 24, -95); c.line_to(-20 + k * 24, -15); c.set_line_width(5); c.set_source_rgba(1, 1, 1, 0.15); c.stroke()
    c.move_to(120, -95); c.line_to(185, -70); c.line_to(185, -40); c.line_to(120, -15); c.close_path()
    c.set_source_rgba(*hexc("#f07a1a")); c.fill_preserve(); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    rrect(c, 8, -2, 26, 46, 10); fill(c, "#f07a1a")
    c.arc(-40, -55, 9, 0, 6.3); c.set_source_rgba(0.3, 0.6, 1, 0.9 if on else 0.35); c.fill()
    c.restore()

random.seed(3)
CRUMBS = [(random.uniform(-320, 320), random.uniform(-85, 85), random.uniform(5, 11), random.uniform(0.6, 1.4), random.choice(("#c48a3a", "#e8c070", "#8a5a2b"))) for _ in range(90)]

def keyboard(c, x, y, T, blow_t):
    c.save(); c.translate(x, y)
    shadow(c, 0, 125, 380, 18, 0.3)
    rrect(c, -360, -110, 720, 220, 26); c.set_source_rgba(*hexc("#3a3d46")); c.fill_preserve(); c.set_line_width(8); c.set_source_rgba(*LINE); c.stroke()
    for r in range(4):
        for k in range(12):
            rrect(c, -335 + k * 56, -90 + r * 46, 46, 38, 7); fill(c, "#f4f5f7")
    rrect(c, -180, 94 - 0, 360, 0, 0)
    for px, py, r, v, col in CRUMBS:
        if blow_t is None or blow_t < 0: dx = dy = 0
        else:
            d = max(0, blow_t - (px + 320) / 900)
            dx = d * d * 2600 * v; dy = -d * 300 * v + d * d * 900
        if px + dx > 700: continue
        c.arc(px + dx, py + dy, r, 0, 6.3); c.set_source_rgba(*hexc(col)); c.fill()
    c.restore()

def demo_wolfbox(c, T, s, E, ep):
    desk(c)
    press = s(1) + ep.lens[1] * 0.7
    blow = T - press if T >= press else None
    keyboard(c, 600, 1250, T, blow)
    on = press <= T < s(2) + 0.3
    hx, hy = hand(150, 1300)
    if T < s(1):
        strichi(c, 150, 1300, T, "sad", (0.3, 0.55), (1, 0.4))
        # finger poke
        c.move_to(hx, hy); c.line_to(hx + 140 + math.sin(T * 9) * 20, hy + 60); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    else:
        m = "teeth" if T < s(2) else "big"
        strichi(c, 150, 1300, T, m, (0.3, 0.55) if T < s(2) else (0.3, 1.0), (1, 0.3), jump=abs(math.sin((T - s(2)) * 6)) * 70 if s(2) < T < s(2) + 1.1 else 0)
        k = eout(seg(T, s(1), s(1) + 0.4))
        duster(c, lerp(-200, hx + 20, k), hy - 10, 0.85, T, on=on, rot=0.25)
        if on:
            for i in range(14):
                ph = (T * 3.5 + i / 14) % 1
                yy = 1160 + (i % 5) * 22 + math.sin(T * 20 + i) * 6
                x0 = hx + 190 + ph * 560
                c.move_to(x0, yy + ph * 40); c.line_to(x0 + 90, yy + ph * 40 + 6)
                c.set_line_width(5); c.set_source_rgba(0.55, 0.8, 1, 0.75 * (1 - ph)); c.stroke()
    if T < s(1):
        burst(c, 850, 780, 130, "BÄH!", col="#ffffff", tcol="#8a5a2b", k=back(seg(T, 0.3, 0.6)), rot=0.1, size=80)
    if press <= T < s(2):
        burst(c, 860, 780, 140, "PFFFT!", col="#7fd3ea", tcol="#16161a", k=back(seg(T, press, press + 0.25)), rot=-0.12, size=60)

def snd_wolfbox(m, s, E, ep):
    press = s(1) + ep.lens[1] * 0.7
    d = s(2) + 0.3 - press; n = int(d * S.SR); t = np.arange(n) / S.SR
    air = S.lp(S.rng.standard_normal(n), 3500) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.2) * 2.2
    m.add(air, press, 0.6); m.add(np.sin(2 * np.pi * 420 * t) * 0.3 * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2), press, 0.3)
    S.pop(m, press, 0.3)

product("wolfbox", folder="g2", out="Strichi testet Druckluftreiniger",
        lines=[(["DU", "PUTZT", "DEINE", "TASTATUR", "NOCH", "MIT", "DEM", "FINGER?"], (3, 7), 0),
               (["EINMAL", "KNOPF", "DRÜCKEN,", "UND", "…"], (1,), 0.15),
               (["WEG!", "KEIN", "EINZIGER", "KRÜMEL", "MEHR."], (0, 3), 1.2),
               (rating_words("DER", ["AKKU-", "DRUCKLUFT-", "REINIGER"], "WOLFBOX", "17.000", "4,6"), (3, 4, 5, 7, 9, 16), 0.3),
               (["KABELLOS,", "DREI", "STUFEN", "UND", "VIER", "AUFSÄTZE.", "FÜR", "TASTATUR,", "AUTO", "UND", "DIE", "GANZE", "WOHNUNG."], (0, 1, 4), 0.2),
               (["UND", "DAS", "GANZE", "FÜR", "UNTER", "FÜNFZIG", "EURO."], (4, 5, 6), 0.2), END],
        name="WOLFBOX MegaFlow 50", rating=4.6, count=17603, price="50 €",
        feats=["Kabellos", "3 Stufen", "4 Aufsätze", "Tastatur · Auto"],
        result="WEG!", result_col="#2bbf4a",
        hero=lambda c, x, y, sc, T: duster(c, x, y + 60 * sc, sc, T, rot=0.0),
        demo=demo_wolfbox, snd=snd_wolfbox,
        text="Krümel in der Tastatur? 😳 Einmal Knopf drücken – weg! 💨 4,6★ bei über 17.000 Bewertungen auf Amazon (Stand 06.12.) – Link in Bio 👆 #gadget #amazonfinds #tastatur #lifehack #fyp #werbung")

# ---------- 2 LISEN car charger
def car_bg(c):
    c.set_source_rgba(*hexc("#9fd3f0")); c.paint()
    c.rectangle(0, 0, W, 600); fill(c, "#bfe3f7")
    c.move_to(0, 560); c.curve_to(300, 500, 780, 500, W, 560); c.line_to(W, H); c.line_to(0, H); c.close_path(); fill(c, "#3a3d46")
    rrect(c, 330, 900, 420, 700, 60); fill(c, "#2a2c33")
    rrect(c, 330, 900, 420, 700, 60); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    c.arc(540, 1150, 70, 0, 6.3); fill(c, "#15161a")

def charger(c, x, y, sc, cableL=0.0, cableR=0.0, endL=None, endR=None):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rrect(c, -90, -80, 180, 160, 30); c.set_source_rgba(*hexc("#6b7480")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    rrect(c, -78, -68, 156, 40, 14); c.set_source_rgba(1, 1, 1, 0.2); c.fill()
    rrect(c, 20, -10, 44, 18, 8); fill(c, "#15161a"); rrect(c, 20, 25, 44, 22, 5); fill(c, "#15161a")
    for side, cl, end in ((-1, cableL, endL), (-0.35, cableR, endR)):
        bx, by = side * 60, 60
        ex, ey = end if end else (bx, by + 40)
        c.move_to(bx, by); c.curve_to(bx, by + 60 * cl + 40, ex, ey - 60, ex, ey)
        c.set_line_width(10); c.set_source_rgba(*LINE); c.stroke()
        rrect(c, ex - 16, ey - 6, 32, 48, 8); fill(c, "#2b2e36")
        rrect(c, ex - 8, ey + 40, 16, 16, 4); fill(c, "#c9d1d8")
    c.restore()

def phone(c, x, y, sc, batt):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rrect(c, -95, -190, 190, 380, 32); fill(c, "#16161a")
    rrect(c, -82, -170, 164, 340, 22); fill(c, "#1e88e5" if batt > 0.95 else "#2a3550")
    rrect(c, -50, -40, 100, 60, 10); c.set_line_width(5); c.set_source_rgba(1, 1, 1, 1); c.stroke()
    rrect(c, -44, -34, 88 * clamp(batt), 48, 6); fill(c, "#2bbf4a" if batt > 0.3 else "#fe2c55")
    text(c, f"{int(batt * 100)}%", 0, 70, 44, "#ffffff", font="Archivo Black")
    c.restore()

random.seed(8)
TANGLE = [[(random.uniform(120, 960), random.uniform(820, 1500)) for _ in range(6)] for _ in range(9)]

def demo_lisen(c, T, s, E, ep):
    car_bg(c)
    pull0, pull1 = s(1) + 0.3, s(1) + 1.6
    retr = s(2) + 0.05
    if T < s(1) + 0.4:
        a = 1 - seg(T, s(1), s(1) + 0.4)
        for i, pts in enumerate(TANGLE):
            c.move_to(*pts[0])
            for j in range(1, len(pts) - 2, 3): c.curve_to(*pts[j], *pts[j + 1], *pts[j + 2])
            c.set_line_width(12); c.set_source_rgba(*(hexc("#f4f5f7") if i % 2 else hexc("#16161a"))[:3], a); c.stroke()
        burst(c, 820, 760, 150, "SALAT!", col="#ffffff", tcol="#fe2c55", k=back(seg(T, 0.3, 0.6)) * a, rot=0.1, size=62)
    k = back(seg(T, s(1), s(1) + 0.4))
    ph = (900, 1000)
    u = ease(seg(T, pull0, pull1)) * (1 - ease(seg(T, retr, retr + 0.35)))
    batt = 0.08 + 0.92 * ease(seg(T, pull1, s(2)))
    if T >= s(1):
        phone(c, ph[0], ph[1], 0.8, batt if T < retr + 0.4 else 1.0)
        c.save(); c.translate(540, 1150); c.scale(k, k); c.translate(-540, -1150)
        bx, by = 540 + 60 * 1.0, 1150 + 60
        endR = (lerp(-21, (ph[0] - 540) / 1.0 - 0, u), lerp(100, (ph[1] + 150 - 1150 - 40), u))
        charger(c, 540, 1150, 1.0, 0, u, None, endR)
        c.restore()
        if retr <= T < retr + 1.2:
            burst(c, 300, 820, 150, "ZACK!", k=back(seg(T, retr, retr + 0.25)), rot=-0.12, size=66)
    mood = "teeth" if T < s(1) else ("smile" if T < s(2) else "big")
    strichi(c, 140, 1330, T, mood, (0.3, 1.0) if mood == "big" else (0.3, 0.4), (1, 0), jump=abs(math.sin((T - s(2)) * 6)) * 70 if s(2) < T < s(2) + 1.1 else 0, sc=1.0)

def snd_lisen(m, s, E, ep):
    S.whoosh(m, s(1) + 0.3, 0.7, 1.3)
    for k in range(10): S.pop(m, s(1) + 0.35 + k * 0.12, 0.05)
    S.sparkle(m, s(1) + 2.0)
    S.whoosh(m, s(2) + 0.02, 0.9, 0.3); S.pop(m, s(2) + 0.38, 0.4)

product("lisen", folder="g3", out="Strichi testet Auto-Ladegeraet",
        lines=[(["SCHON", "WIEDER", "KABELSALAT", "IM", "AUTO?"], (2,), 0),
               (["KABEL", "RAUSZIEHEN,", "HANDY", "LADEN,", "UND", "…"], (1,), 0.15),
               (["ZACK!", "ES", "ROLLT", "SICH", "VON", "SELBST", "WIEDER", "EIN."], (0, 2, 7), 0.6),
               (rating_words("DAS", ["AUTO-", "LADEGERÄT"], "LISEN", "25.000", "4,6"), (3, 4, 6, 8, 14), 0.3),
               (["ZWEI", "KABEL", "ZUM", "RAUSZIEHEN", "UND", "ZWEI", "WEITERE", "ANSCHLÜSSE.", "EINFACH", "IN", "DEN", "ZIGARETTEN-", "ANZÜNDER."], (0, 3, 5, 7), 0.2),
               (["UND", "DAS", "GANZE", "FÜR", "UNTER", "25", "EURO."], (4, 5, 6), 0.2), END],
        name="LISEN Auto-Ladegerät", rating=4.6, count=25527, price="25 €",
        feats=["2 Kabel zum Ausziehen", "2 extra Anschlüsse", "rollt sich selbst ein", "Zigarettenanzünder"],
        hero=lambda c, x, y, sc, T: charger(c, x, y, sc),
        demo=demo_lisen, snd=snd_lisen,
        text="Nie wieder Kabelsalat im Auto 🚗 Kabel rausziehen, laden – zack, rollt sich wieder ein ⚡ 4,6★ bei über 25.000 Bewertungen auf Amazon (Stand 06.12.) – Link in Bio 👆 #gadget #amazonfinds #auto #autozubehör #fyp #werbung")

# ---------- 3 GAIATOP hand warmer
random.seed(5)
SNOW = [(random.uniform(0, W), random.uniform(0, H), random.uniform(4, 10), random.uniform(0.5, 1.5)) for _ in range(90)]

def winter_bg(c, T, warm=0.0):
    c.set_source_rgba(*hexc("#bcd9ee")); c.paint()
    c.set_source_rgba(1, 0.7, 0.4, 0.35 * warm); c.paint()
    c.rectangle(0, 1400, W, H - 1400); fill(c, "#f7fbff")
    c.move_to(0, 1400); c.curve_to(300, 1370, 700, 1430, W, 1395); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    for x, y, r, v in SNOW:
        yy = (y + T * 120 * v) % H; xx = x + math.sin(T + y) * 20
        c.arc(xx, yy, r, 0, 6.3); c.set_source_rgba(1, 1, 1, 0.9); c.fill()

def warmer(c, x, y, sc, T, heat=0.0, open_=0.0):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    if heat > 0:
        for r, a in ((150, 0.12), (115, 0.2), (85, 0.3)):
            c.arc(0, 0, r, 0, 6.3); c.set_source_rgba(1, 0.55, 0.15, a * heat); c.fill()
    for side in ((-1, 1) if open_ > 0 else (0,)):
        c.save(); c.translate(side * 70 * open_, 0); c.rotate(side * 0.25 * open_)
        c.save(); c.scale(0.82, 1)
        c.arc(0, 0, 80, 0, 6.3); c.restore()
        c.set_source_rgba(*hexc("#2f6b3a")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
        if side == 1 or (side == 0 and False):
            c.save(); c.scale(0.68, 0.85); c.arc(0, 0, 80, 0, 6.3); c.restore(); fill(c, "#f2e9a5")
            c.arc(0, 15, 30, 0, 6.3); fill(c, "#8a5a2b")
            c.arc(-14, -30, 4, 0, 6.3); fill(c, "#16161a"); c.arc(14, -30, 4, 0, 6.3); fill(c, "#16161a")
        c.restore()
    c.restore()

def demo_gaiatop(c, T, s, E, ep):
    press = s(1) + ep.lens[1] * 0.6
    heat = ease(seg(T, press, press + 1.6))
    winter_bg(c, T, heat)
    cold = 1 - heat
    hx, hy = hand(330, 1320, 1.2)
    mood = "teeth" if T < press else ("o" if T < s(2) else "big")
    strichi(c, 330, 1320, T, mood, (0.3, 0.6) if T < s(2) else (1, 1), (1, 0), sc=1.2, shiver=cold if T < press + 0.8 else 0,
            jump=abs(math.sin((T - s(2)) * 6)) * 70 if s(2) < T < s(2) + 1.1 else 0)
    if T < s(2):
        warmer(c, hx + 20, hy, 0.8, T, heat)
    else:
        warmer(c, 540, 820, 1.0 * back(seg(T, s(2), s(2) + 0.4)), T, 1.0, open_=1)
    if heat > 0:
        for i in range(6):
            ph = (T * 0.8 + i / 6) % 1
            x0 = hx + 20 + (i - 2.5) * 30
            c.move_to(x0, hy - 70 - ph * 260)
            for k in range(8): c.line_to(x0 + math.sin(k + T * 5 + i) * 12, hy - 70 - ph * 260 - k * 14)
            c.set_line_width(6); c.set_source_rgba(1, 0.45, 0.1, 0.7 * (1 - ph) * heat); c.stroke()
    # thermometer
    c.save(); c.translate(900, 1050)
    rrect(c, -30, -300, 60, 330, 30); fill(c, "#ffffff"); rrect(c, -30, -300, 60, 330, 30); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    lvl = lerp(0.12, 0.95, heat)
    col = (lerp(0.3, 1, heat), lerp(0.6, 0.3, heat), lerp(1, 0.1, heat), 1)
    rrect(c, -14, 10 - 290 * lvl, 28, 290 * lvl, 12); c.set_source_rgba(*col); c.fill()
    c.arc(0, 40, 48, 0, 6.3); c.set_source_rgba(*col); c.fill_preserve(); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    c.restore()
    if T < s(1) + 0.3:
        burst(c, 700, 760, 140, "BRRR!", col="#e8f6ff", tcol="#1e88e5", k=back(seg(T, 0.3, 0.6)), rot=0.1, size=66)

def snd_gaiatop(m, s, E, ep):
    press = s(1) + ep.lens[1] * 0.6
    S.wind(m, 0, press + 0.5, 0.45)
    S.pop(m, press, 0.4); S.riser(m, press, 1.4, 0.35); S.sparkle(m, press + 1.4)

product("gaiatop", folder="g4", out="Strichi testet Handwaermer",
        lines=[(["EISKALTE", "HÄNDE", "IM", "WINTER?"], (0, 1), 0),
               (["EINMAL", "EINSCHALTEN,", "UND", "…"], (1,), 0.15),
               (["SCHON", "WIRD’S", "SCHÖN", "WARM.", "AHHH!"], (3, 4), 1.0),
               (rating_words("DIE", ["HANDWÄRMER"], "GAIATOP", "3.600", "4,4"), (2, 3, 5, 7, 13), 0.3),
               (["GLEICH", "ZWEI", "STÜCK,", "WIEDERAUFLADBAR,", "DREI", "WÄRMESTUFEN,", "UND", "SIE", "HALTEN", "MAGNETISCH", "ZUSAMMEN."], (1, 3, 5, 9), 0.2),
               (["UND", "DAS", "GANZE", "FÜR", "UNTER", "25", "EURO."], (4, 5, 6), 0.2), END],
        name="Gaiatop Handwärmer (2er-Pack)", rating=4.4, count=3642, price="25 €",
        feats=["2 Stück", "wiederaufladbar", "3 Wärmestufen", "magnetisch"],
        hero=lambda c, x, y, sc, T: warmer(c, x, y, sc, T, 0.6, open_=1),
        demo=demo_gaiatop, snd=snd_gaiatop,
        text="Eiskalte Hände? 🥶 Einmal einschalten – und es wird schön warm 🔥 4,4★ bei über 3.600 Bewertungen auf Amazon (Stand 06.12.) – Link in Bio 👆 #gadget #amazonfinds #winter #handwärmer #fyp #werbung")

# ---------- 4 STIKKI cleaning putty
random.seed(12)
DIRT = [(random.uniform(-150, 150), random.uniform(-22, 22), random.uniform(4, 9), random.choice(("#7a6a58", "#a08f78", "#5a4b3c"))) for _ in range(60)]

def big_phone(c, dirt):
    c.save(); c.translate(540, 1500)
    rrect(c, -420, -900, 840, 1000, 110); fill(c, "#1b1c22")
    rrect(c, -420, -900, 840, 1000, 110); c.set_line_width(9); c.set_source_rgba(*LINE); c.stroke()
    rrect(c, -380, -860, 760, 760, 80); fill(c, "#2a3550")
    # bottom edge with port
    rrect(c, -420, -60, 840, 120, 50); fill(c, "#3a3d46")
    for k in range(6): c.arc(-330 + k * 22, 0, 7, 0, 6.3); fill(c, "#15161a")
    for k in range(6): c.arc(220 + k * 22, 0, 7, 0, 6.3); fill(c, "#15161a")
    rrect(c, -170, -34, 340, 68, 34); fill(c, "#0d0e12")
    for px, py, r, col in DIRT[:int(len(DIRT) * dirt)]:
        c.arc(px, py, r, 0, 6.3); c.set_source_rgba(*hexc(col)); c.fill()
    c.restore()

def putty(c, x, y, sc, squash=0.0, dirty=0.0):
    c.save(); c.translate(x, y); c.scale(sc * (1 + 0.25 * squash), sc * (1 - 0.25 * squash))
    c.move_to(-150, 60); c.curve_to(-170, -80, -60, -140, 0, -130); c.curve_to(80, -140, 170, -70, 150, 60)
    c.curve_to(100, 90, -100, 90, -150, 60); c.close_path()
    c.set_source_rgba(*hexc("#8e3fbf")); c.fill_preserve(); c.set_line_width(8); c.set_source_rgba(*LINE); c.stroke()
    c.arc(-60, -70, 22, 0, 6.3); c.set_source_rgba(1, 1, 1, 0.3); c.fill()
    for px, py, r, col in DIRT[:int(len(DIRT) * dirty)]:
        c.arc(px * 0.8, 70 + py * 0.6, r, 0, 6.3); c.set_source_rgba(*hexc(col)); c.fill()
    c.restore()

def tin(c, x, y, sc, T):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rrect(c, -150, -60, 300, 130, 30); fill(c, "#6a2b94"); rrect(c, -150, -60, 300, 130, 30); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    rrect(c, -160, -95, 320, 60, 26); fill(c, "#8e3fbf"); rrect(c, -160, -95, 320, 60, 26); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    putty(c, 0, -150, 0.45)
    for k, dx in enumerate((200, 240)):
        c.move_to(dx, 70); c.line_to(dx + 25, -120); c.set_line_width(12); c.set_source_rgba(*LINE); c.stroke()
    c.restore()

def demo_stikki(c, T, s, E, ep):
    c.set_source_rgba(*hexc("#e9e3f2")); c.paint()
    down0, down1 = s(1) + 0.2, s(1) + 0.9
    up0, up1 = s(2) - 0.2, s(2) + 0.35
    clean = T >= up0 + 0.15
    zoom = 1 + 0.35 * ease(seg(T, 0.2, s(1))) * (1 - ease(seg(T, s(2) + 0.6, s(2) + 1.2)))
    c.save(); c.translate(540, 1500); c.scale(zoom, zoom); c.translate(-540, -1500)
    big_phone(c, 0 if clean else 1)
    if T >= s(1):
        yd = lerp(700, 1400, ease(seg(T, down0, down1)))
        yy = lerp(yd, 820, ease(seg(T, up0, up1)))
        sq = ease(seg(T, down1 - 0.1, down1 + 0.2)) * (1 - ease(seg(T, up0, up0 + 0.2)))
        putty(c, 540, yy, 1.0, squash=sq + 0.1 * math.sin(T * 14) * (down1 < T < up0), dirty=1 if clean else 0)
    if clean:
        for i, (sx, sy) in enumerate(((400, 1470), (660, 1450), (540, 1530))):
            sparkle(c, sx, sy, 34, math.sin(math.pi * seg(T, up1 + i * 0.1, up1 + 1.0 + i * 0.1)), "#ffffff")
    c.restore()
    mood = "sad" if T < s(1) else ("o" if T < up1 else "big")
    strichi(c, 150, 1180, T, mood, (0.3, 1.0) if mood != "o" else (0.3, 0.4), (1, 0.4), sc=0.9,
            jump=abs(math.sin((T - up1) * 6)) * 60 if up1 < T < up1 + 1.1 else 0)
    if T < s(1) + 0.2:
        burst(c, 820, 760, 130, "?!", col="#ffffff", tcol="#fe2c55", k=back(seg(T, 0.4, 0.7)), rot=0.1, size=80)
    if up1 <= T < s(3):
        burst(c, 820, 760, 140, "IGITT!" if T < s(2) + 1.3 else "SAUBER!", col="#2bbf4a" if T >= s(2) + 1.3 else "#ffffff",
              tcol="#ffffff" if T >= s(2) + 1.3 else "#8a5a2b", k=back(seg(T, up1, up1 + 0.25)), rot=-0.1, size=52)

def snd_stikki(m, s, E, ep):
    down1 = s(1) + 0.9
    n = int(0.6 * S.SR); t = np.arange(n) / S.SR
    m.add(S.lp(S.rng.standard_normal(n), 400) * np.exp(-t * 4) * 3, down1 - 0.1, 0.4)
    S.thud(m, down1, 0.5)
    m.add(S.lp(S.rng.standard_normal(n), 900) * np.sin(np.pi * t / 0.6) * 2, s(2) - 0.25, 0.4)
    S.pop(m, s(2) + 0.3, 0.4); S.sting(m, s(2) + 0.35, 0.15); S.sparkle(m, s(2) + 1.3)

product("stikki", folder="g5", out="Strichi testet Reinigungsknete",
        lines=[(["SCHAU", "MAL,", "WAS", "IN", "DEINER", "LADEBUCHSE", "STECKT."], (5,), 0),
               (["KNETE", "DRAUF,", "KURZ", "DRÜCKEN,", "UND", "…"], (0, 3), 0.15),
               (["IGITT!", "ABER", "JETZT", "IST", "ALLES", "BLITZSAUBER."], (0, 5), 0.9),
               (rating_words("DIE", ["REINIGUNGS-", "KNETE"], "STIKKI", "10.000", "4,4"), (3, 4, 6, 8, 14), 0.3),
               (["MIT", "ZWEI", "PRÄZISIONS-", "TOOLS,", "FÜR", "LADEBUCHSE,", "KOPFHÖRER", "UND", "HANDY."], (1, 2, 3, 5, 6, 8), 0.2),
               (["UND", "DAS", "GANZE", "FÜR", "UNTER", "FÜNFZEHN", "EURO."], (4, 5, 6), 0.2), END],
        name="STIKKI Reinigungsknete", rating=4.4, count=10346, price="15 €",
        feats=["Reinigungsknete", "2 Präzisions-Tools", "Ladebuchse", "Kopfhörer"],
        hero=lambda c, x, y, sc, T: tin(c, x, y, sc, T),
        demo=demo_stikki, snd=snd_stikki,
        text="Schau mal, was in deiner Ladebuchse steckt 🤢 Knete drauf – blitzsauber ✨ 4,4★ bei über 10.000 Bewertungen auf Amazon (Stand 06.12.) – Link in Bio 👆 #gadget #amazonfinds #iphone #cleaning #fyp #werbung")

# ---------- 5 SHADOWHAWK flashlight
random.seed(21)
STARS = [(random.uniform(0, W), random.uniform(0, 700), random.uniform(1.5, 4)) for _ in range(60)]

def night_scene(c, lit):
    c.set_source_rgba(*hexc("#0d1230")); c.paint()
    for x, y, r in STARS: c.arc(x, y, r, 0, 6.3); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    c.rectangle(0, 1400, W, H - 1400); fill(c, "#1c2a1c" if not lit else "#4f8a3c")
    for tx, th in ((640, 520), (860, 640), (1010, 480)):
        c.move_to(tx - 110, 1400); c.line_to(tx, 1400 - th); c.line_to(tx + 110, 1400); c.close_path()
        fill(c, "#2d6b3a" if lit else "#0f1a12")
        c.rectangle(tx - 18, 1400, 36, 50); fill(c, "#6b4a2b" if lit else "#120d08")
    # cat
    c.save(); c.translate(790, 1390)
    col = "#8a8f99" if lit else "#06070a"
    c.save(); c.scale(1, 1.2); c.arc(0, -60, 55, 0, 6.3); c.restore(); fill(c, col)
    c.arc(0, -150, 42, 0, 6.3); fill(c, col)
    for sx in (-1, 1):
        c.move_to(sx * 15, -180); c.line_to(sx * 38, -215); c.line_to(sx * 40, -165); c.close_path(); fill(c, col)
    c.move_to(50, -20); c.curve_to(120, -20, 120, -110, 90, -130); c.set_line_width(14); c.set_source_rgba(*hexc(col)); c.stroke()
    ec = (0.2, 1, 0.4, 1)
    for sx in (-1, 1): c.arc(sx * 16, -155, 9, 0, 6.3); c.set_source_rgba(*ec); c.fill()
    if lit:
        c.move_to(-12, -130); c.curve_to(-5, -122, 5, -122, 12, -130); c.set_line_width(4); c.set_source_rgba(*LINE); c.stroke()
    c.restore()

def flashlight(c, x, y, sc, on=False, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    rrect(c, -20, -34, 200, 68, 22); c.set_source_rgba(*hexc("#22242b")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    for k in range(6):
        c.move_to(20 + k * 22, -30); c.line_to(20 + k * 22, 30); c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.12); c.stroke()
    c.move_to(180, -34); c.line_to(250, -55); c.line_to(250, 55); c.line_to(180, 34); c.close_path()
    c.set_source_rgba(*hexc("#2b2e36")); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    rrect(c, 246, -50, 14, 100, 6); fill(c, "#fff6c9" if on else "#9aa3ad")
    rrect(c, 70, -42, 34, 14, 6); fill(c, "#1e88e5")
    c.restore()

def demo_shadowhawk(c, T, s, E, ep):
    click = s(1) + ep.lens[1] * 0.55
    on = T >= click
    hx, hy = hand(170, 1330, 1.1)
    fx, fy = hx + 10, hy
    rot = -0.18
    night_scene(c, False)
    if on:
        # beam: lit scene clipped to cone
        bx, by = fx + math.cos(rot) * 260, fy + math.sin(rot) * 260
        ang = rot; spread = 0.32
        c.save()
        c.move_to(bx, by - 30); c.line_to(bx + math.cos(ang - spread) * 1500, by + math.sin(ang - spread) * 1500)
        c.line_to(bx + math.cos(ang + spread) * 1500, by + math.sin(ang + spread) * 1500); c.line_to(bx, by + 30); c.close_path()
        c.clip(); night_scene(c, True)
        c.paint_with_alpha(0)
        c.set_source_rgba(1, 0.97, 0.75, 0.25); c.paint()
        c.restore()
        fl = 1 - seg(T, click, click + 0.35)
        if fl > 0: c.set_source_rgba(1, 1, 1, 0.8 * fl); c.paint()
    if not on:
        c.set_source_rgba(0, 0, 0, 0.55); c.paint()
    m = "o" if T < click else ("big" if T > s(2) else "o")
    strichi(c, 170, 1330, T, m, (0.3, 0.55), (1, -0.2), sc=1.1,
            jump=abs(math.sin((T - s(2)) * 6)) * 60 if s(2) < T < s(2) + 1.1 else 0)
    if not on:
        c.set_source_rgba(0, 0, 0, 0.6); c.paint()
        for sx in (-1, 1): c.arc(170 + sx * 18 + 12, 1330 - 1.1 * 160, 9, 0, 6.3); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
    flashlight(c, fx, fy, 0.8, on=on, rot=rot)
    if click <= T < click + 1.2:
        burst(c, 330, 760, 120, "KLICK!", col="#ffffff", tcol="#16161a", k=back(seg(T, click, click + 0.2)), rot=-0.1, size=56)

def snd_shadowhawk(m, s, E, ep):
    click = s(1) + ep.lens[1] * 0.55
    S.crickets(m, 0, click, 0.08); S.drone(m, 0, click, 0.2, 50)
    S.pop(m, click, 0.5); S.hit(m, click + 0.02, 1.0, 1.0, 60); S.riser(m, click - 0.6, 0.6, 0.35); S.sparkle(m, click + 0.2)

product("shadowhawk", folder="g6", out="Strichi testet Taschenlampe",
        lines=[(["DAS", "IST", "KEINE", "NORMALE", "TASCHENLAMPE."], (2, 4), 0),
               (["STOCKDUNKEL,", "EIN", "KLICK,", "UND", "…"], (0, 2), 0.15),
               (["WOW!", "PLÖTZLICH", "IST", "ALLES", "TAGHELL."], (0, 4), 0.8),
               (rating_words("DIE", ["TASCHENLAMPE"], "SHADOWHAWK", "34.000", "4,5"), (3, 5, 7, 13), 0.3),
               (["PER", "USB", "AUFLADBAR,", "WASSERDICHT", "UND", "FÜNF", "LICHTMODI.", "PERFEKT", "FÜRS", "AUTO", "ODER", "DEN", "NOTFALL."], (1, 3, 5, 6, 12), 0.2),
               (["UND", "DAS", "GANZE", "FÜR", "UNTER", "25", "EURO."], (4, 5, 6), 0.2), END],
        name="Shadowhawk Taschenlampe", rating=4.5, count=34906, price="25 €",
        feats=["USB aufladbar", "wasserdicht", "5 Lichtmodi", "Auto & Notfall"],
        hero=lambda c, x, y, sc, T: flashlight(c, x - 120 * sc, y, sc, on=True),
        demo=demo_shadowhawk, snd=snd_shadowhawk,
        text="Das ist keine normale Taschenlampe 🔦 Ein Klick – und alles ist taghell 😳 4,5★ bei über 34.000 Bewertungen auf Amazon (Stand 06.12.) – Link in Bio 👆 #gadget #amazonfinds #taschenlampe #outdoor #fyp #werbung")

# ---------------------------------------------------------------- shared parts
def ratingcard(c, T, t0, rating, count):
    k = back(seg(T, t0, t0 + 0.4))
    if k <= 0: return
    c.save(); c.translate(540, 1000); c.scale(k, k); c.rotate(-0.015)
    rrect(c, -400, -260, 800, 520, 40); fill(c, "#ffffff")
    rrect(c, -400, -260, 800, 520, 40); c.set_line_width(8); c.set_source_rgba(*LINE); c.stroke()
    r = lerp(0, rating, eout(seg(T, t0 + 0.3, t0 + 1.5)))
    text(c, f"{r:.1f}".replace(".", ","), 0, -60, 170, "#16161a", font="Archivo Black")
    stars(c, 0, 40, r, 90)
    n = int(lerp(0, count, eout(seg(T, t0 + 0.6, t0 + 2.6))))
    text(c, f"{n:,}".replace(",", ".") + " Bewertungen", 0, 150, 52, "#16161a", font="DM Sans", bold=True)
    text(c, "laut Amazon · Stand 06.12.2026", 0, 215, 34, "#8a8d94", font="DM Sans")
    c.restore()

def build(key):
    p = P[key]
    ep = Ep(p["folder"], p["lines"], tail=2.4, start=0.15)
    s, E = ep.S, ep.E

    def frame(c, T):
        sh = 0
        for t0, a in ((0.15, 16), (s(2), 12)):
            if t0 <= T < t0 + 0.4: sh = a * (1 - (T - t0) / 0.4)
        c.save()
        if sh: c.translate(math.sin(T * 97) * sh, math.cos(T * 71) * sh)
        if T < s(3):
            p["demo"](c, T, s, E, ep)
            if s(2) <= T < s(3):
                for i, (sx, sy) in enumerate(((420, 900), (700, 960), (560, 1150), (820, 1200))):
                    sparkle(c, sx, sy, 34, math.sin(math.pi * seg(T, s(2) + i * 0.12, s(2) + 1.1 + i * 0.12)), "#ffe27a")
        elif T < s(4):
            room(c)
            c.set_source_rgba(0.97, 0.95, 0.9, 0.6); c.paint()
            namepill(c, T, s(3) + 0.1, p["name"])
            if T < s(3) + 1.8:
                k = back(seg(T, s(3), s(3) + 0.4))
                p["hero"](c, 540, 1050, 1.6 * k, T)
            ratingcard(c, T, s(3) + 1.6, p["rating"], p["count"])
        elif T < s(5):
            room(c)
            p["hero"](c, 800, 1230, 0.9, T)
            strichi(c, 150, 1270, T, "big", (0.3, 1.0), (1, 0))
            per = ep.lens[4] / len(p["feats"])
            for i, it in enumerate(p["feats"]):
                t0 = s(4) + 0.3 + i * per * 0.8
                k = back(seg(T, t0, t0 + 0.3))
                if k <= 0: continue
                c.save(); c.translate(560, 640 + i * 105); c.scale(k, k)
                rrect(c, -340, -42, 680, 84, 42); fill(c, "#ffffff")
                rrect(c, -340, -42, 680, 84, 42); c.set_line_width(5); c.set_source_rgba(*LINE); c.stroke()
                text(c, it, 30, 16, 42, "#16161a", font="Archivo Black")
                check(c, -285, 0, 0.9)
                c.restore()
        elif T < s(6):
            room(c)
            p["hero"](c, 230, 1300, 0.7, T)
            k = back(seg(T, s(5) + ep.lens[5] * 0.5, s(5) + ep.lens[5] * 0.5 + 0.35))
            if k > 0:
                c.save(); c.translate(640, 900); c.scale(k, k); c.rotate(-0.08)
                c.move_to(-300, -130); c.line_to(250, -130); c.line_to(340, 0); c.line_to(250, 130); c.line_to(-300, 130); c.close_path()
                c.set_source_rgba(*hexc("#ffc21a")); c.fill_preserve(); c.set_line_width(9); c.set_source_rgba(*LINE); c.stroke()
                c.arc(240, 0, 20, 0, 6.3); fill(c, "#f1e6d6")
                text(c, "UNTER", -30, -40, 60, "#16161a", font="Archivo Black")
                text(c, p["price"], -30, 85, 140, "#c8423b", font="Archivo Black")
                c.restore()
                text(c, "Preis laut Amazon, Stand 06.12.2026", 540, 1085, 34, "#55585f", font="DM Sans")
            strichi(c, 860, 1330, T, "big", (1, 1), (-1, 0), sc=0.9)
        else:
            room(c)
            p["hero"](c, 540, 1050, 1.3, T)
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
        S.hit(m, 0.15, 1.0); S.whoosh(m, 0.05); S.boing(m, 0.45)
        p["snd"](m, s, E, ep)
        S.hit(m, s(2), 0.9); S.win(m, s(2) + 0.1, 0.3); S.boing(m, s(2) + 0.4)
        S.whoosh(m, s(3), 0.7); S.pop(m, s(3) + 0.1, 0.3)
        S.whoosh(m, s(3) + 1.5, 0.6); S.ticks(m, s(3) + 1.9, s(3) + 3.9, 0.25, start_gap=0.12, min_gap=0.05); S.sparkle(m, s(3) + 4.0, 0.2)
        per = ep.lens[4] / len(p["feats"])
        for i in range(len(p["feats"])): S.pop(m, s(4) + 0.3 + i * per * 0.8, 0.3)
        S.hit(m, s(5) + ep.lens[5] * 0.5, 0.9); S.win(m, s(5) + ep.lens[5] * 0.5 + 0.1, 0.3)
        S.whoosh(m, s(6) - 0.1, 0.8); S.pop(m, s(6) + 0.1, 0.3); S.pop(m, s(6) + ep.lens[6] * 0.3, 0.35); S.endpad(m, s(6) + 0.5, 0.1)
        m.save(path)
    return ep, frame, sound

if __name__ == "__main__":
    key, mode = sys.argv[1], sys.argv[2]
    ep, frame, sound = build(key)
    if mode == "stills":
        s = ep.S
        ts = [float(x) for x in sys.argv[3:]] or [0.9, s(1) + 1.0, s(2) - 0.3, s(2) + 0.5, s(3) + 4.0, s(4) + 2.5, s(5) + 1.8, s(6) + 4]
        render(frame, ep.dur, None, only=ts, prefix=f"out/{key}")
        print("dur", round(ep.dur, 2), [round(t, 2) for t in ts])
    else:
        render(frame, ep.dur, f"out/{key}_v.mp4"); sound(f"out/{key}.wav")
        S.finish(ep, f"out/{key}.wav", f"out/{key}_v.mp4", f"out/{P[key]['out']}.mp4")
        print("dur", ep.dur)

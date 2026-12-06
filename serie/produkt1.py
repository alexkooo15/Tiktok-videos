import cairo, math, subprocess, sys
import film
from film import (burst, W, H, FPS, clamp, seg, ease, eout, back, lerp, hexc, rrect, fill, shadow, glow,
                  text, caption, algo, sparkle, LINE)

DUR = 22.0
import json, os
VT = json.load(open("out/voice_p1.json")) if os.path.exists("out/voice_p1.json") else []
def per(i, n): return VT[i]["dur"] / n * 0.97 if VT else 0.26
CREAM = "#f7f1e3"

# ---------- seven-segment display ----------
SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
        "7": "abc", "8": "abcdefg", "9": "abcdfg", " ": ""}
def seg7(c, x, y, h, ch, col, off=(1, 1, 1, 0.07)):
    w = h * 0.55; th = h * 0.13
    P = {"a": (0, 0, w, 0), "b": (w, 0, w, h / 2), "c": (w, h / 2, w, h), "d": (0, h, w, h),
         "e": (0, h / 2, 0, h), "f": (0, 0, 0, h / 2), "g": (0, h / 2, w, h / 2)}
    for k, (x1, y1, x2, y2) in P.items():
        c.move_to(x + x1, y + y1); c.line_to(x + x2, y + y2)
        c.set_line_width(th); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(*(hexc(col) if k in SEGS[ch] else off)); c.stroke()
    return w + h * 0.3

def led(c, x, y, label, value, col, blink=1.0, unit="%"):
    rrect(c, x, y, 470, 250, 18); fill(c, "#101012")
    c.set_line_width(8); rrect(c, x, y, 470, 250, 18); c.set_source_rgba(*LINE); c.stroke()
    text(c, label, x + 235, y + 52, 40, "#ffffff", font="DM Sans", bold=True)
    s = f"{value:>3d}"
    cx = x + 40
    cc = hexc(col); cc = (cc[0], cc[1], cc[2], blink)
    for ch in s: cx += seg7(c, cx, y + 85, 120, ch, cc)
    if unit: text(c, unit, cx + 30, y + 205, 80, cc, font="DM Sans", bold=True, align="l")

def bg(c):
    c.set_source_rgba(*hexc(CREAM)); c.paint()
    c.rectangle(0, 1420, W, H - 1420); fill(c, "#d8d4cb")
    c.move_to(0, 1420); c.line_to(W, 1420); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    # speed lines
    c.set_line_width(3)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        c.move_to(540 + math.cos(a) * 620, 900 + math.sin(a) * 620); c.line_to(540 + math.cos(a) * 900, 900 + math.sin(a) * 900)
        c.set_source_rgba(0, 0, 0, 0.06); c.stroke()

def phone(c, x, y, pct, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -45, -80, 90, 160, 16); fill(c, "#1d1f27")
    rrect(c, -36, -68, 72, 136, 8); fill(c, "#eaf4ff")
    col = "#e5243f" if pct < 20 else ("#f5b01a" if pct < 60 else "#2bbf4a")
    rrect(c, -22, -12, 40, 22, 4); c.set_line_width(4); c.set_source_rgba(*LINE); c.stroke()
    c.rectangle(-20, -10, 36 * max(0.04, pct / 100), 18); fill(c, col)
    c.restore()

def powerbank(c, x, y, sc=1.0, rot=0.0, shine=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    rrect(c, -75, -125, 150, 250, 30)
    g = cairo.LinearGradient(-75, 0, 75, 0); g.add_color_stop_rgb(0, *hexc("#3a3f4d")[:3]); g.add_color_stop_rgb(1, *hexc("#1f222b")[:3])
    c.set_source(g); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*LINE); c.stroke()
    for i in range(4):
        c.arc(-30 + i * 20, 80, 6, 0, 2 * math.pi); fill(c, "#2bd4ff")
    rrect(c, -22, -125, 44, 12, 4); fill(c, "#9aa3b8")
    if shine > 0:
        c.save(); rrect(c, -75, -125, 150, 250, 30); c.clip()
        sx = lerp(-200, 200, shine)
        c.move_to(sx - 30, -140); c.line_to(sx + 10, -140); c.line_to(sx - 60, 140); c.line_to(sx - 100, 140); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.45); c.fill(); c.restore()
    c.restore()

def featurechip(c, t, t0, txt, y):
    k = back(seg(t, t0, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate(540 + (1 - clamp(k)) * 400, y)
    rrect(c, -400, -50, 800, 100, 26); fill(c, "#ffcf3a")
    c.set_line_width(7); rrect(c, -400, -50, 800, 100, 26); c.set_source_rgba(*LINE); c.stroke()
    c.arc(-340, 0, 28, 0, 2 * math.pi); fill(c, "#2bbf4a")
    c.move_to(-355, 0); c.line_to(-342, 14); c.line_to(-322, -14); c.set_line_width(8); c.set_source_rgba(1, 1, 1, 1); c.stroke()
    text(c, txt, -295, 17, 48, "#16161a", font="DM Sans", bold=True, align="l")
    c.restore()

def pct_at(T):
    if T < 9.0: return 1
    return int(lerp(1, 100, eout(seg(T, 9.0, 16.0))))

FONT = "Archivo Black"
def kara(c, T, t0, words, per=0.26, y=300, size=78, hl=()):
    if T < t0: return
    c.select_font_face(FONT, 0, 0); c.set_font_size(size)
    sp = c.text_extents(" ").x_advance + 6
    ws = [(w, c.text_extents(w).x_advance) for w in words]
    lines, cur, wsum = [], [], 0
    for i, (w, wd) in enumerate(ws):
        if cur and wsum + wd > 940: lines.append(cur); cur, wsum = [], 0
        cur.append(i); wsum += wd + sp
    if cur: lines.append(cur)
    idx = int((T - t0) / per)
    for li, line in enumerate(lines):
        total = sum(ws[i][1] for i in line) + sp * (len(line) - 1)
        x = 540 - total / 2; yy = y + li * size * 1.15
        for i in line:
            w, wd = ws[i]
            if i in hl and i <= idx:
                c.save(); c.translate(x + wd / 2, yy - size * 0.36); c.rotate(-0.02)
                rrect(c, -wd / 2 - 14, -size * 0.62, wd + 28, size * 1.2, 14); fill(c, "#ffc21a"); c.restore()
                col = "#111111"; ol = 0
            else:
                col = "#ffffff" if i <= idx else (0.62, 0.62, 0.62, 1); ol = 14
            pop = 1.0
            if i == idx: pop = 1 + 0.12 * (1 - clamp((T - t0 - idx * per) / 0.12))
            c.save(); c.translate(x + wd / 2, yy); c.scale(pop, pop); c.translate(-(x + wd / 2), -yy)
            c.move_to(x, yy); c.text_path(w)
            if ol:
                c.set_source_rgba(0, 0, 0, 0.9); c.set_line_width(ol); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
            c.set_source_rgba(*hexc(col)); c.fill(); c.restore()
            x += wd + sp

def namepill(c, T, t0, label):
    k = back(seg(T, t0, t0 + 0.3))
    if k <= 0: return
    c.select_font_face("DM Sans", 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(54)
    w = c.text_extents(label).x_advance + 70
    c.save(); c.translate(540, 1575); c.scale(k, k)
    rrect(c, -w / 2, -48, w, 96, 48); fill(c, (0.08, 0.08, 0.1, 0.88))
    text(c, label, 0, 19, 54, "#ffffff", font="DM Sans", bold=True); c.restore()

def pill(c, T, t0, t1, label):
    k = back(seg(T, t0, t0 + 0.3)) * (1 - seg(T, t1, t1 + 0.2))
    if k <= 0: return
    c.select_font_face("DM Sans", 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(58)
    w = c.text_extents(label).x_advance + 80
    c.save(); c.translate(540, 1300); c.rotate(-0.03); c.scale(k, k)
    rrect(c, -w / 2, -52, w, 104, 52); fill(c, "#ffc21a")
    text(c, label, 0, 20, 58, "#111111", font="DM Sans", bold=True); c.restore()

def frame(c, T):
    shake = 10 if 0.3 < T < 0.8 else 0
    c.save()
    if shake: c.translate(math.sin(T * 90) * shake, math.cos(T * 70) * shake)
    bg(c)
    pct = pct_at(T)
    # LED counters like a scoreboard
    blink = 1.0 if pct > 1 or int(T * 4) % 2 else 0.25
    c.save(); c.translate(540, 560); c.scale(0.62, 0.62); c.translate(-235, -125)
    led(c, 0, 0, "DEIN AKKU", pct, "#e5243f" if pct < 20 else ("#f5b01a" if pct < 60 else "#7dff4a"), blink)
    c.restore()
    # main character
    mood = "teeth" if T < 5.5 else ("o" if T < 9.0 else ("smile" if pct < 80 else "big"))
    jump = math.sin(math.pi * seg(T, 16.0, 16.6)) * 140 + (math.sin(math.pi * seg(T, 17.0, 17.6)) * 100)
    mx = 330 if T < 4.0 else lerp(330, 300, seg(T, 4, 5))
    arms = (0.25, 0.7) if T < 16 else (1, 1)
    algo(c, mx, 1150 - jump, 1.35, T, eyes=1, mouth=mood, arms=arms, look=(0.6, 0.6) if T < 4 else (1, 0),
         squash=0.05 * math.sin(T * 30) if T < 4 else 0)
    hx = mx + 1.35 * 100; hy = 1150 - jump - 1.35 * 60
    if T < 16: phone(c, hx + 30, hy - 30, pct, rot=0.15)
    # friend walks in (green shirt)
    fin = eout(seg(T, 4.0, 4.8))
    if fin > 0:
        fx = lerp(1300, 790, fin)
        bob = math.sin(T * 14) * 8 if fin < 1 else 0
        algo(c, fx, 1150 + bob, 1.35, T, eyes=1, mouth="smile" if T < 9 else "big", arms=(0.25, 0.55 if T < 8 else 0.3),
             look=(-1, 0), shirt="#7cc35a")
    # powerbank: in friend's hand, then big reveal, then cable to phone
    if 4.8 < T < 6.0:
        powerbank(c, 790 - 1.35 * 100, 1150 - 1.35 * 40, 0.5, rot=-0.2)
    rev = seg(T, 6.0, 6.4); outv = seg(T, 8.4, 8.9)
    if 6.0 <= T < 8.9:
        sc = lerp(0.5, 1.6, back(rev)) * (1 - outv * 0.7)
        powerbank(c, lerp(540, 560, outv), lerp(900, 1150, outv), sc, rot=lerp(-0.2, 0.08, rev), shine=seg(T, 6.4, 7.2))

    if T >= 8.9:
        # placed between them, cable to phone
        hero = eout(seg(T, 8.9, 9.4))
        px, py = 540, lerp(1330, 1090, hero)
        powerbank(c, px, py, lerp(0.5, 1.05, hero), rot=0.0, shine=seg(T, 9.4, 10.2) + seg(T, 13.0, 13.8))
        if T < 16:
            c.move_to(px, py - 130); c.curve_to(px - 20, py - 230, hx + 80, hy - 120, hx + 30, hy - 110)
            c.set_line_width(8); c.set_source_rgba(*LINE); c.stroke()
            if int(T * 6) % 2: sparkle(c, hx + 30, hy - 110, 22, 1, "#ffcf3a")
    # captions: word-by-word like product channels
    if T < 4.0:
        kara(c, T, 0.15, ["HANDY", "LEER.", "ZUG", "WEG.", "KEIN", "KABEL."], per=per(0, 6), hl=(4, 5))
        burst(c, 830, 950, 140, "1 %!!", k=back(seg(T, 0.4, 0.7)), rot=0.12)
    elif T < 6.0:
        kara(c, T, 4.0, ["BIS", "SEIN", "KUMPEL", "DAS", "HIER", "RAUSHOLT…"], per=per(1, 6), hl=(3, 4))
    elif T < 9.0:
        kara(c, T, 6.1, ["DIE", "SLIM-POWERBANK."], per=per(2, 2), hl=(1,))
        burst(c, 820, 760, 120, "WOW!", k=back(seg(T, 6.4, 6.7)) * (1 - seg(T, 8.4, 8.8)), rot=0.15)
    elif T < 12.5:
        kara(c, T, 9.0, ["SO", "DÜNN", "WIE", "DEIN", "HANDY."], per=per(3, 5), hl=(3, 4))
        pill(c, T, 9.8, 12.3, "dünn wie ein Handy")
    elif T < 16.0:
        kara(c, T, 12.5, ["UND", "SIE", "PASST", "IN", "JEDE", "TASCHE."], per=per(4, 6), hl=(4, 5))
        pill(c, T, 13.2, 15.8, "passt in die Hosentasche")
    elif T < 18.0:
        kara(c, T, 16.0, ["100 %.", "ZUG", "ERWISCHT."], per=per(5, 3), hl=(0,))
        burst(c, 820, 800, 150, "100 %!", col="#7dff4a", tcol="#16161a", k=back(seg(T, 16.0, 16.3)), rot=-0.1)
    if 6.4 < T < 18.0: namepill(c, T, 6.4, "Slim-Powerbank")
    if T >= 18.0:
        c.set_source_rgba(0, 0, 0, 0.6 * eout(seg(T, 18.0, 18.3))); c.paint()
        kara(c, T, 18.2, ["WELCHES", "GADGET", "SOLL", "STRICHI", "ALS", "NÄCHSTES", "TESTEN?", "FOLG", "MIR", "FÜR", "TEIL", "2!"], per=per(6, 12), y=470, size=74, hl=(1, 7, 8))
        k = back(seg(T, 18.6, 19.0))
        if k > 0:
            pul = 1 + 0.05 * math.sin(T * 9)
            c.save(); c.translate(540, 1150); c.scale(k * pul, k * pul)
            rrect(c, -330, -80, 660, 160, 80); fill(c, "#fe2c55")
            text(c, "+ FOLGEN", 0, 38, 100, "#ffffff"); c.restore()
            text(c, "Morgen: Produkt Nr. 2", 540, 1340, 56, (1, 1, 1, clamp(k)), font="DM Sans", bold=True)
            text(c, "Schreib's in die Kommentare", 540, 1420, 46, (1, 0.81, 0.23, clamp(k)), font="DM Sans", bold=True)
    c.restore()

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
        render("out/p", only=[float(x) for x in sys.argv[2:]])
    else:
        render(sys.argv[2])

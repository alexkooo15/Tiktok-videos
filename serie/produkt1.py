import cairo, math, subprocess, sys
import film
from film import (burst, W, H, FPS, clamp, seg, ease, eout, back, lerp, hexc, rrect, fill, shadow, glow,
                  text, caption, algo, sparkle, LINE)

DUR = 22.0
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

def led(c, x, y, label, value, col, blink=1.0):
    rrect(c, x, y, 470, 250, 18); fill(c, "#101012")
    c.set_line_width(8); rrect(c, x, y, 470, 250, 18); c.set_source_rgba(*LINE); c.stroke()
    text(c, label, x + 235, y + 52, 40, "#ffffff", font="DM Sans", bold=True)
    s = f"{value:>3d}"
    cx = x + 40
    cc = hexc(col); cc = (cc[0], cc[1], cc[2], blink)
    for ch in s: cx += seg7(c, cx, y + 85, 120, ch, cc)
    text(c, "%", cx + 30, y + 205, 80, cc, font="DM Sans", bold=True, align="l")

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

def frame(c, T):
    shake = 10 if 0.3 < T < 0.8 else 0
    c.save()
    if shake: c.translate(math.sin(T * 90) * shake, math.cos(T * 70) * shake)
    bg(c)
    pct = pct_at(T)
    # LED counters like a scoreboard
    blink = 1.0 if pct > 1 or int(T * 4) % 2 else 0.25
    led(c, 305, 190, "DEIN AKKU", pct, "#e5243f" if pct < 20 else ("#f5b01a" if pct < 60 else "#7dff4a"), blink)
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
        burst(c, 540, 560, 270, "SLIM-POWERBANK", k=back(seg(T, 6.2, 6.5)) * (1 - outv), size=48)
    if T >= 8.9:
        # placed between them, cable to phone
        px, py = 560, 1330
        powerbank(c, px, py, 0.5, rot=0.0)
        if T < 16:
            c.move_to(px, py - 62); c.curve_to(px - 40, py - 200, hx + 60, hy + 160, hx + 30, hy + 50)
            c.set_line_width(8); c.set_source_rgba(*LINE); c.stroke()
            if int(T * 6) % 2: sparkle(c, hx + 30, hy + 50, 22, 1, "#ffcf3a")
    # captions
    if T < 4.0:
        caption(c, T, [("HANDY LEER.", None), ("ZUG WEG.", "#e5243f")], 0.2, y=560, size=110)
        burst(c, 820, 900, 150, "1 %!!", k=back(seg(T, 0.4, 0.7)), rot=0.12)
    elif T < 6.0:
        caption(c, T, [("„BRO… NIMM", None), ("MEINE.“", "#2bbf4a")], 4.4, y=560, size=110)
    elif T < 9.0:
        pass
    elif T < 16.6:
        featurechip(c, T, 9.6, "So dünn wie dein Handy", 540)
        featurechip(c, T, 11.4, "Passt in jede Hosentasche", 655)
        featurechip(c, T, 13.2, "Lädt dich überall auf", 770)
    else:
        burst(c, 760, 760, 190, "100 %!", col="#7dff4a", tcol="#16161a", k=back(seg(T, 16.0, 16.3)), rot=-0.1)
    if T >= 18.0:
        c.set_source_rgba(0, 0, 0, 0.6 * eout(seg(T, 18.0, 18.3))); c.paint()
        caption(c, T, [("WELCHES GADGET", None), ("TESTET STRICHI", "#ffcf3a"), ("ALS NÄCHSTES?", "#ffcf3a")], 18.1, y=640, size=96)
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

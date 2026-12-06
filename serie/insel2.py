import cairo, math, subprocess, sys, wave, random
from film import (burst, W, H, FPS, clamp, seg, ease, eout, back, lerp, hexc, rrect, fill, shadow, glow,
                  text, caption, algo, sparkle, LINE)
from insel1 import sky, sea, palm, beach, daycounter, STARS
from produkt1 import kara

DUR = 33.0
VO = [
 (0.3, ["GESTERN", "DACHTE", "ER", "NOCH,", "ER", "WÄRE", "ALLEIN", "AUF", "DIESER", "INSEL."], (6,)),
 (3.5, ["DOCH", "DANN", "KAM", "ETWAS", "AUS", "DEM", "WASSER.", "LANGSAM.", "IMMER", "NÄHER."], (3, 8, 9)),
 (7.6, ["ER", "GRIFF", "NACH", "EINEM", "STOCK,", "UND", "DANN:"], (4,)),
 (10.2, ["„HEY,", "KEINE", "PANIK!", "ICH", "BIN", "AUCH", "HIER", "GESTRANDET!“"], (1, 2, 7)),
 (13.7, ["DIE", "ROTEN", "AUGEN?", "NUR", "SEINE", "TAUCHERLAMPE."], (5,)),
 (16.8, ["TAG", "2.", "ZU", "ZWEIT", "BAUEN", "SIE", "EINE", "HÜTTE", "AUS", "PALMENBLÄTTERN."], (0, 1, 7)),
 (20.7, ["„UND", "RATE", "MAL,", "WAS", "ICH", "NOCH", "GERETTET", "HABE!“"], (6,)),
 (23.5, ["DOCH", "BEVOR", "ER", "DIE", "TASCHE", "ÖFFNEN", "KANN,", "SIEHT", "STRICHI", "ETWAS", "IM", "SAND."], (9, 11)),
 (27.1, ["FUSSSPUREN.", "UND", "SIE", "GEHÖREN", "KEINEM", "VON", "BEIDEN."], (0, 4)),
 (30.4, ["FOLG", "MIR", "FÜR", "TAG", "3!"], (0, 1)),
]
LENS = []
for i in range(1, 11):
    with wave.open(f"vi2/l{i}.wav") as w: LENS.append(w.getnframes() / w.getframerate())

def subtitles(c, T):
    for i, (t0, words, hl) in enumerate(VO):
        end = VO[i + 1][0] if i + 1 < len(VO) else DUR
        if t0 <= T < end:
            per = LENS[i] / len(words) * 0.96
            chunks = []; cur = []
            for j, w in enumerate(words):
                cur.append(j)
                if len(cur) == 3 or (w.endswith((".", "!", "?", ":", ",", "“")) and len(cur) >= 2): chunks.append(cur); cur = []
            if cur: chunks.append(cur)
            idx = int((T - t0) / per)
            for ch in chunks:
                if ch[0] <= max(0, idx) <= ch[-1] or (idx > ch[-1] and ch is chunks[-1]):
                    sub = [words[j] for j in ch]; subhl = tuple(k for k, j in enumerate(ch) if j in hl)
                    kara(c, T, t0 + ch[0] * per, sub, per=per, y=420, size=84, hl=subhl)

def night(c, t, zoom=1.0, fx=230, fy=1040):
    c.save(); c.translate(fx, fy); c.scale(zoom, zoom); c.translate(-fx, -fy)
    sky(c, [(0, "#03040c"), (0.6, "#0b1430"), (1, "#121b3a")])
    for sx, sy, r in STARS:
        c.arc(sx, sy, r, 0, 2 * math.pi); fill(c, (1, 1, 1, 0.4 + 0.4 * math.sin(t * 2 + sx)))
    c.arc(870, 780, 60, 0, 2 * math.pi); fill(c, "#f3efd2")
    sea(c, t, 1000, ["#0d1d3d", "#0b1834", "#08122a"], amp=10)

def sand_night(c):
    c.move_to(0, 1210)
    for x in range(0, W + 41, 40): c.line_to(x, 1200 + math.sin(x / 200) * 25)
    c.line_to(W, H); c.line_to(0, H); c.close_path(); fill(c, "#4a4060")

def flashlight(c, x, y, rot, on=1.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -18, -18, 90, 36, 10); fill(c, "#2b2e3a")
    rrect(c, 66, -26, 26, 52, 8); fill(c, "#40455a")
    for dy in (-10, 10):
        glow(c, 92, dy, 40, "#fe2c55", 0.7 * on)
        c.arc(92, dy, 6, 0, 2 * math.pi); fill(c, (1, 0.3, 0.4, 1))
    c.restore()

def figure_silhouette(c, x, y, rise, t):
    c.save(); c.translate(x, y)
    c.move_to(-60, 120); c.curve_to(-70, -40, -45, -150, 0, -160); c.curve_to(45, -150, 70, -40, 60, 120); c.close_path()
    fill(c, (0.01, 0.02, 0.05, 0.95))
    for ex in (-20, 20):
        glow(c, ex, -100, 30, "#fe2c55", 0.8 * rise)
        c.arc(ex, -100, 7, 0, 2 * math.pi); fill(c, (1, 0.25, 0.35, rise))
    c.restore()

def hut(c, x, y, k):
    if k <= 0: return
    c.save(); c.translate(x, y)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    poles = ((-170, 0, 0, -260), (170, 0, 0, -260), (-120, 0, -120, -150), (120, 0, 120, -150))
    for i, (x1, y1, x2, y2) in enumerate(poles):
        p = clamp(k * 4 - i)
        if p <= 0: continue
        c.move_to(x1, y1); c.line_to(lerp(x1, x2, p), lerp(y1, y2, p)); c.set_line_width(16); c.set_source_rgba(*hexc("#7a5234")); c.stroke()
    leaves = clamp(k * 2 - 1)
    for i in range(int(leaves * 7)):
        a = i / 7
        c.save(); c.translate(lerp(-150, 150, a), -60 - math.sin(math.pi * a) * 170); c.rotate(lerp(-0.9, 0.9, a))
        c.move_to(-90, 0); c.curve_to(-40, -50, 40, -50, 90, 0); c.curve_to(40, 30, -40, 30, -90, 0); fill(c, "#2e9e5b"); c.restore()
    c.restore()

def bag(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -60, -70, 120, 140, 30); c.set_source_rgba(*hexc("#b0743f")); c.fill_preserve(); c.set_line_width(6); c.set_source_rgba(*LINE); c.stroke()
    rrect(c, -40, -20, 80, 50, 12); c.set_source_rgba(*hexc("#8a5a30")); c.fill_preserve(); c.stroke()
    c.restore()

PRINTS = [(lerp(380, 900, i / 9) + (22 if i % 2 else -22), 1780 - i * 34, i) for i in range(10)]
def footprints(c, k):
    for x, y, i in PRINTS:
        a = clamp(k * 10 - i)
        if a <= 0: continue
        c.save(); c.translate(x, y); c.rotate(0.9)
        c.save(); c.scale(0.6, 1); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore(); fill(c, (0.33, 0.2, 0.08, 0.85 * a))
        for tx in (-22, -8, 6, 20):
            c.arc(tx * 0.6, -40, 7, 0, 2 * math.pi); fill(c, (0.33, 0.2, 0.08, 0.85 * a))
        c.restore()

def frame(c, T):
    shake = 0
    for t0, d, a in ((9.6, 0.5, 20), (27.1, 0.6, 18), (30.4, 0.4, 12)):
        if t0 <= T < t0 + d: shake = a * (1 - (T - t0) / d)
    c.save()
    if shake: c.translate(math.sin(T * 91) * shake, math.cos(T * 73) * shake)
    if T < 16.6:
        # ---- night: creature approaches, reveal ----
        z = 1 + 0.25 * ease(seg(T, 3.5, 9.6))
        night(c, T, zoom=z, fx=420, fy=1100)
        appr = ease(seg(T, 3.5, 9.4))
        if T < 9.6:
            cx = lerp(230, 820, appr); cy = lerp(940, 1190, appr)
            sc = lerp(0.6, 1.3, appr)
            c.save(); c.translate(cx, cy); c.scale(sc, sc); figure_silhouette(c, 0, 0, 1, T); c.restore()
            if appr < 0.35: sea(c, T, 1035, ["#0b1834"], amp=8, layers=1)
        sand_night(c)
        palm(c, 120, 1350, T, col="#163b2c", trunk="#3b2a2a")
        armed = T > 7.8
        jit = math.sin(T * 60) * 5 if 3.5 < T < 10.2 else 0
        mood = "o" if T < 10.2 else ("sad" if T < 11.2 else "big")
        algo(c, 360 + jit, 1300, 1.25, T, eyes=1.2 if T < 10.2 else 1, mouth=mood, look=(1, -0.2), arms=(0.2, 0.9 if armed else 0.1))
        if armed and T < 12:
            c.move_to(360 + 1.25 * 95, 1300 - 1.25 * 150); c.line_to(360 + 1.25 * 60, 1300 - 1.25 * 360)
            c.set_line_width(14); c.set_source_rgba(*hexc("#7a5234")); c.stroke()
        c.restore(); c.save()
        if 9.6 <= T < 10.4:
            f = 1 - seg(T, 9.6, 10.4)
            glow(c, 820, 1000, 1400, "#ffffff", 0.95 * f)
        if T >= 9.6:
            bob = math.sin(T * 3) * 5
            algo(c, 780, 1300 + bob, 1.25, T, eyes=1, mouth="big" if T < 13.7 else "smile", look=(-1, 0), arms=(0.75, 0.3), shirt="#7cc35a")
            flashlight(c, 780 - 1.25 * 90, 1300 - 1.25 * 115, -0.3, on=1)
            for i in range(5):
                ph = (T * 1.2 + i / 5) % 1
                c.arc(760 + i * 15, 1300 - 1.25 * 200 + ph * 300, 6, 0, 2 * math.pi); fill(c, (0.5, 0.8, 1, 0.8 * (1 - ph)))
            burst(c, 820, 860, 120, "HEY!", k=back(seg(T, 10.2, 10.5)) * (1 - seg(T, 12.8, 13.2)), rot=0.12)
        if 13.7 <= T < 16.6:
            k = back(seg(T, 13.9, 14.3))
            if k > 0:
                c.save(); c.translate(540, 880); c.scale(k, k)
                rrect(c, -260, -60, 520, 120, 60); fill(c, "#ffc21a")
                text(c, "Taucherlampe!", 0, 20, 58, "#111111", font="DM Sans", bold=True); c.restore()
        daycounter(c, "NACHT 1")
    else:
        # ---- day 2 ----
        beach(c, T, [(0, "#7cc6f0"), (0.6, "#ffd9b0"), (1, "#ffe9c9")], sun=(260, 640, "#fff2b0"))
        if T < 17.0:
            c.set_source_rgba(1, 1, 1, 1 - seg(T, 16.6, 17.0)); c.paint()
        pan = ease(seg(T, 23.8, 26.5))
        c.save(); c.translate(0, -pan * 160)
        c.save(); c.translate(540, 1215); c.scale(1.4, 1.4); c.translate(-540, -1215)
        hut(c, 540, 1215, seg(T, 16.8, 20.3) if T < 23.8 else 1); c.restore()
        footprints(c, seg(T, 26.6, 28.6))
        algo(c, 260, 1290, 1.2, T, eyes=1.2 if T > 26.9 else 1, mouth="o" if T > 23.5 else "big",
             look=(0.8, 1) if T > 23.5 else (1, 0), arms=(0.2, 0.4 + 0.3 * math.sin(T * 8)) if T < 20.3 else (0.2, 0.3))
        algo(c, 830, 1290, 1.2, T, eyes=1, mouth="big" if T < 26.9 else "o", look=(-1, 0) if T < 26.9 else (0.5, 1),
             arms=(0.85 if 20.3 < T < 26.9 else 0.3, 0.3), shirt="#7cc35a")
        if T > 20.3:
            bag(c, 830 - 1.2 * 100, 1290 - 1.2 * 140, 0.8)
        if 20.8 < T < 23.4:
            burst(c, 650, 980, 100, "?", k=back(seg(T, 20.8, 21.1)), rot=0.1, size=110)
        c.restore()
        if T > 27.1:
            k = back(seg(T, 27.1, 27.4))
            c.save(); c.translate(260, 1290 - 1.2 * 260 - pan * 160); c.scale(k, k)
            text(c, "!", 0, 0, 170, "#fe2c55", outline=14); c.restore()
        daycounter(c, "TAG 2")
    c.restore()
    if T >= 30.3:
        c.set_source_rgba(0, 0, 0, 0.55 * eout(seg(T, 30.3, 30.6))); c.paint()
        k2 = back(seg(T, 30.4, 30.8)); pul = 1 + 0.05 * math.sin(T * 9)
        c.save(); c.translate(540, 1150); c.scale(k2 * pul, k2 * pul)
        rrect(c, -330, -80, 660, 160, 80); fill(c, "#fe2c55")
        text(c, "+ FOLGEN", 0, 38, 100, "#ffffff"); c.restore()
        text(c, "Tag 3 kommt morgen", 540, 1330, 54, (1, 1, 1, clamp(k2)), font="DM Sans", bold=True)
    subtitles(c, T)
    g = cairo.RadialGradient(540, 960, 500, 540, 960, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    c.set_source(g); c.paint()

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
        render("out/t2", only=[float(x) for x in sys.argv[2:]])
    else:
        render(sys.argv[2])

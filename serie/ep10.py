import sys, math
from islelib import *
import soundlib as S

ep = Ep("e10", [
 (["NOCH", "60", "SEKUNDEN", "BIS", "ZUR", "FLUT."], (1, 2, 5), 0),
 (["„ZIEH!", "ZIEH!", "ZIEH!“"], (0, 1, 2), 0.2),
 (["MIT", "DEM", "SEIL", "AUS", "DER", "TASCHE", "BEKOMMEN", "SIE", "DIE", "KISTE", "FREI."], (2, 10), 0.2),
 (["SIE", "RENNEN", "ZURÜCK.", "DAS", "WASSER", "BIS", "ZU", "DEN", "KNIEN.", "BIS", "ZUR", "HÜFTE."], (4, 8, 11), 0.2),
 (["GESCHAFFT.", "IN", "LETZTER", "SEKUNDE."], (0, 3), 0.3),
 (["SIE", "ÖFFNEN", "DIE", "KISTE.", "DARIN:", "EIN", "ALTES", "FUNKGERÄT."], (3, 7), 0.3),
 (["UND", "PLÖTZLICH", "KNACKT", "ES.", "EINE", "STIMME:"], (2, 5), 0.3),
 (["„HIER", "IST", "…“"], (0, 1), 0.3),
 (["FOLG", "MIR", "FÜR", "TAG", "11!"], (0, 1), 1.1),
])
s = ep.S
FREE = s(2) + ep.lens[2] * 0.85

def secs(T): return max(1, lerp(60, 1, ease(seg(T, s(0), s(4)))))

def water_over(c, y, T, a=0.75):
    c.move_to(0, H)
    for x in range(0, W + 41, 40): c.line_to(x, y + math.sin(x / 90 + T * 3) * 14)
    c.line_to(W, H); c.close_path(); fill(c, (0.18, 0.55, 0.7, a))

def frame(c, T):
    a = shake_at(T, [(FREE, 0.4, 14), (s(4), 0.5, 12), (s(7), 0.4, 10)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T < s(3):
        lowtide_bg(c, T, tide=0, path=1)
        free = seg(T, FREE, FREE + 0.4)
        crate(c, 540, 1300 - free * 40, 0.9, sunk=0.6 * (1 - free))
        hx = 860
        c.move_to(540 + 90, 1260); c.curve_to(700, 1250 + math.sin(T * 20) * 8, 760, 1280, hx - 40, 1330)
        c.set_line_width(10); c.set_source_rgba(*hexc("#c49a5a")); c.stroke()
        pull = 0.06 * math.sin(T * 18)
        strichi(c, 820, 1500, 1.0, T, mouth="teeth", look=(-1, 0.4), arms=(0.5, 0.5), tilt=0.25, squash=pull)
        kumpel(c, 960, 1520, 1.0, T, mouth="teeth", look=(-1, 0.4), arms=(0.5, 0.5), tilt=0.25, squash=-pull)
        water_over(c, lerp(1700, 1580, seg(T, 0, s(3))), T)
        if s(1) < T < FREE:
            per = ep.lens[1] / 3; i = int((T - s(1)) / per)
            if i < 3: burst(c, [300, 540, 780][i], 1020, 100, "ZIEH!", k=back(seg(T, s(1) + i * per, s(1) + i * per + 0.2)), rot=0.1 * (i - 1), size=44)
        if FREE < T < FREE + 1.0:
            burst(c, 300, 1050, 120, "FREI!", col="#2bbf4a", tcol="#ffffff", k=back(seg(T, FREE, FREE + 0.25)), rot=-0.1)
    elif T < s(4):
        k = seg(T, s(3), s(4))
        lowtide_bg(c, T, tide=0, path=1)
        wy = lerp(1650, 1380, k)
        for i, (fn, x0) in enumerate(((strichi, 360), (kumpel, 700))):
            bob = abs(math.sin(T * 12 + i)) * 20
            fn(c, x0, 1450 - bob, 1.15, T, mouth="teeth", look=(0, 0), arms=(0.3 + 0.3 * math.sin(T * 12 + i), 0.3 - 0.3 * math.sin(T * 12 + i)))
        crate(c, 540, 1420 - abs(math.sin(T * 12)) * 15, 0.55)
        water_over(c, wy, T, 0.7)
        label = "KNIE" if k < 0.55 else "HÜFTE"
        rrect(c, 760, wy - 150, 220, 70, 35); fill(c, "#ffc21a"); text(c, label, 870, wy - 100, 40, "#111111", font="Archivo Black")
    else:
        day_bg(c, T)
        water_over(c, 1180, T, 0.5)
        kalle(c, 150, 1320, 1.0, T, mouth="big", look=(1, 0), arms=(1, 1) if T < s(5) else (0.3, 0.3))
        strichi(c, 380, 1350, 1.0, T, mouth="big" if T < s(5) else "o", eyes=1.2 if T > s(6) else 1, look=(1, 0.5),
                tilt=-0.2 if T < s(4) + 1.2 else 0)
        kumpel(c, 900, 1350, 1.0, T, mouth="big" if T < s(5) else "o", eyes=1.2 if T > s(6) else 1, look=(-1, 0.5),
               tilt=0.2 if T < s(4) + 1.2 else 0)
        op = ease(seg(T, s(5) + 0.6, s(5) + 1.3))
        crate(c, 640, 1360, 0.85, open_=op)
        if op > 0.5:
            rk = back(seg(T, s(5) + 1.4, s(5) + 1.9))
            c.save(); c.translate(640, 1300 - 260 * rk); c.scale(rk * 1.5, rk * 1.5)
            radio(c, 0, 0, 0.7, T, on=1.0 if T > s(6) else 0.0); c.restore()
            if T > s(5) + 1.4: glow(c, 640, 1180, 260, "#7dff8a", 0.2 + 0.1 * math.sin(T * 6))
        if s(4) < T < s(4) + 1.6:
            burst(c, 540, 900, 160, "GESCHAFFT!", col="#2bbf4a", tcol="#ffffff", k=back(seg(T, s(4), s(4) + 0.3)), rot=-0.08, size=46)
        if T > s(6):
            gl = seg(T, s(6), s(6) + 0.3)
            if int(T * 20) % 3 == 0 and T < s(7) + 0.4:
                c.set_source_rgba(1, 1, 1, 0.12 * gl); c.paint()
        if T > s(7):
            k = back(seg(T, s(7), s(7) + 0.3))
            c.save(); c.translate(540, 820); c.scale(k, k)
            rrect(c, -330, -80, 660, 160, 30); fill(c, (0.05, 0.08, 0.05, 0.9))
            text(c, "„HIER IST …“", 0, 30, 84, "#7dff8a", font="Archivo Black"); c.restore()
    if T < s(5):
        blink = 1 if secs(T) > 10 or int(T * 5) % 2 else 0.4
        if T < s(4) + 1.6: timer_card(c, 540, 720, secs(T), col="#e5243f" if blink > 0.5 else "#5a1a20")
    daytag(c, "TAG 10")
    fade_black(c, T, s(3)); fade_black(c, T, s(4))
    endcard(c, T, s(8) - 0.1, "Tag 11 kommt morgen")
    ep.subtitles(c, T)
    vignette(c)

def sound(path):
    m = S.Mix(ep.dur)
    S.waves(m, 0, ep.dur, 0.35); S.drone(m, 0, s(4), 0.3, 50)
    S.ticks(m, 0.1, s(4), 0.45, 0.25, 0.09)
    S.beat(m, 0, s(4), 0.45, 150)
    per = ep.lens[1] / 3
    for i in range(3): S.whoosh(m, s(1) + i * per, 0.6); S.thud(m, s(1) + i * per, 0.4)
    S.hit(m, FREE, 1.0); S.splash(m, FREE + 0.1, 0.5)
    S.splash(m, s(3), 0.5, 3.5); S.riser(m, s(3), s(4) - s(3))
    S.hit(m, s(4), 1.0); S.win(m, s(4) + 0.1); S.boing(m, s(4) + 0.3)
    S.creak(m, s(5) + 0.6, 0.5); S.sparkle(m, s(5) + 1.4)
    S.drone(m, s(5), ep.dur, 0.25, 45)
    S.static(m, s(6), s(7) + 1.3 - s(6), 0.3)
    S.hit(m, s(7), 0.8); S.sting(m, s(7) + 0.05)
    S.hit(m, s(8) - 0.1, 0.9, 2.0, 40); S.endpad(m, s(8))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e10")
    else:
        render(frame, ep.dur, "out/e10_v.mp4"); sound("out/e10.wav")
        S.finish(ep, "out/e10.wav", "out/e10_v.mp4", "out/Insel Tag 10.mp4")
        print("dur", ep.dur)

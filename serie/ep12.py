import sys, math
from islelib import *
import soundlib as S

ep = Ep("e12", [
 (["TAG", "12.", "DAS", "BOOT", "IST", "DA."], (0, 1, 3), 0),
 (["KEINER", "WILL", "DEN", "ANDEREN", "ZURÜCKLASSEN."], (4,), 0.2),
 (["„GEHT", "IHR", "ZWEI.", "DAS", "HIER", "IST", "MEIN", "ZUHAUSE.“"], (7,), 0.3),
 (["KALLE", "BLEIBT", "FREIWILLIG.", "EIN", "LETZTES", "WINKEN", "AM", "STRAND."], (2, 5), 0.3),
 (["„DANKE,", "KALLE.", "FÜR", "ALLES.“"], (1, 3), 0.2),
 (["DOCH", "ALS", "DAS", "BOOT", "ABLEGT,", "SIEHT", "STRICHI", "NOCH", "ETWAS", "IM", "SAND."], (8, 10), 0.5),
 (["NEUE", "FUSSSPUREN.", "UND", "SIE", "SIND", "RIESIG."], (0, 1, 5), 0.4),
 (["SOLL", "ES", "STAFFEL", "2", "GEBEN?", "FOLG", "MIR", "UND", "SCHREIB’S", "IN", "DIE", "KOMMENTARE!"], (2, 3, 5, 6), 0.6),
])
s = ep.S

def frame(c, T):
    a = shake_at(T, [(s(6), 0.6, 16)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T < s(3):
        day_bg(c, T)
        arr = eout(seg(T, 0, s(1)))
        boat(c, lerp(1300, 640, arr), 1000, 1.0, T)
        sadm = T > s(1)
        strichi(c, 200, 1350, 1.05, T, mouth="sad" if sadm else "big", look=(1, -0.3) if T < s(1) else (1, 0))
        kumpel(c, 430, 1350, 1.05, T, mouth="sad" if sadm else "big", look=(1, 0))
        talk = s(2) < T < s(3)
        kalle(c, 830, 1350, 1.2, T, mouth="o" if talk and int(T * 8) % 2 else "smile", look=(-1, 0), arms=(0.3, 0.6) if talk else (0.3, 0.3))
        if talk:
            k = back(seg(T, s(2) + 0.3, s(2) + 0.6))
            c.save(); c.translate(830, 880); c.scale(k, k)
            c.move_to(0, 30); c.curve_to(-60, -30, -30, -80, 0, -40); c.curve_to(30, -80, 60, -30, 0, 30); fill(c, "#fe2c55"); c.restore()
        daytag(c, "TAG 12")
    elif T < s(5):
        sunset_bg(c, T)
        leave = ease(seg(T, s(3), s(5) + 1.0))
        bx = lerp(640, 380, leave); by = lerp(1000, 960, leave); bs = lerp(1.0, 0.55, leave)
        c.save(); c.translate(bx, by); c.scale(bs, bs)
        strichi(c, -60, -150, 0.55, T, mouth="smile", arms=(0.3, 1.0))
        kumpel(c, 60, -150, 0.55, T, mouth="sad" if T < s(4) else "smile", arms=(1.0, 0.3))
        c.restore()
        boat(c, bx, by, bs, T)
        kalle(c, 760, 1380, 1.2, T, mouth="smile", look=(-1, -0.3), arms=(0.3, 0.8 + 0.2 * math.sin(T * 8)))
        for i in range(3):
            sparkle(c, 760 + (i - 1) * 140, 900 + i * 40, 24, 0.6 + 0.4 * math.sin(T * 3 + i), "#ffe8a0")
        daytag(c, "TAG 12")
    else:
        dark = seg(T, s(5), s(6))
        sunset_bg(c, T)
        c.set_source_rgba(0.05, 0.03, 0.12, 0.55 * dark); c.paint()
        zoom = 1 + 0.35 * ease(seg(T, s(6), s(7)))
        c.save(); c.translate(540, 1550); c.scale(zoom, zoom); c.translate(-540, -1550)
        footprints(c, seg(T, s(5) + 1.5, s(6) + 0.8), 200, 1900, 860, 1250, n=6, scale=2.6, col=(0.22, 0.13, 0.05))
        c.restore()
        if T < s(6):
            boat(c, 250, 960, 0.45, T)
        if T > s(6):
            k = back(seg(T, s(6), s(6) + 0.3))
            c.save(); c.translate(820, 980); c.scale(k, k); text(c, "?!", 0, 0, 200, "#fe2c55", outline=16); c.restore()
        if T >= s(7) - 0.1:
            c.set_source_rgba(0, 0, 0, 0.55 * eout(seg(T, s(7) - 0.1, s(7) + 0.3))); c.paint()
            poll(c, T, s(7), "STAFFEL 2?", ["JA, BITTE!", "NEIN"])
        daytag(c, "TAG 12")
    fade_black(c, T, s(3)); fade_black(c, T, s(5))
    if T > s(7) + ep.lens[7] * 0.45:
        k2 = back(seg(T, s(7) + ep.lens[7] * 0.45, s(7) + ep.lens[7] * 0.45 + 0.4)); pul = 1 + 0.05 * math.sin(T * 9)
        c.save(); c.translate(540, 1560); c.scale(k2 * pul, k2 * pul)
        rrect(c, -300, -75, 600, 150, 75); fill(c, "#fe2c55"); text(c, "+ FOLGEN", 0, 34, 92, "#ffffff"); c.restore()
    ep.subtitles(c, T)
    vignette(c)

def sound(path):
    m = S.Mix(ep.dur)
    S.waves(m, 0, ep.dur, 0.3); S.horn(m, 0.4, 0.2, 2.0)
    S.melody(m, 0.3, s(1), 0.08, notes=(392, 494, 587, 659), step=0.4)
    S.drone(m, s(1), s(3), 0.15, 55, rise=False)
    S.melody(m, s(2), s(5) + 0.5, 0.09, notes=(330, 392, 440, 392, 349, 330, 294, 330), step=0.55)
    S.sparkle(m, s(3) + 0.5); S.horn(m, s(3) + 0.2, 0.15, 1.5)
    S.drone(m, s(5), ep.dur, 0.35, 42); S.wind(m, s(5), s(7), 0.3)
    for k in range(6): S.thud(m, s(5) + 1.5 + k * 0.35, 0.8)
    S.heartbeat(m, s(5) + 0.8, s(6))
    S.hit(m, s(6), 1.2, 2.0, 38); S.sting(m, s(6) + 0.05)
    S.hit(m, s(7), 0.7); S.whoosh(m, s(7)); S.win(m, s(7) + ep.lens[7] * 0.45, 0.15)
    S.endpad(m, s(7) + 1.0, 0.12)
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e12")
    else:
        render(frame, ep.dur, "out/e12_v.mp4"); sound("out/e12.wav")
        S.finish(ep, "out/e12.wav", "out/e12_v.mp4", "out/Insel Tag 12.mp4")
        print("dur", ep.dur)

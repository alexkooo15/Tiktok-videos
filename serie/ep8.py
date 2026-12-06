import sys, math
from islelib import *
import soundlib as S
from insel2 import hut

ep = Ep("e8", [
 (["IN", "DER", "NACHT", "KOMMT", "DER", "STURM."], (5,), 0),
 (["DER", "WIND", "REISST", "IHRE", "HÜTTE", "IN", "STÜCKE."], (2, 4, 6), 0.2),
 (["„UNSERE", "HÜTTE!", "EINFACH", "WEG!“"], (1, 3), 0.2),
 (["SIE", "RETTEN", "SICH", "ZU", "KALLE.", "UND", "DER", "HOLT", "ETWAS", "UNTER", "SEINEM", "BETT", "HERVOR."], (4, 8), 0.4),
 (["„EINE", "KARTE.", "ICH", "HAB", "SIE", "VOR", "ZWEI", "JAHREN", "GEFUNDEN.“"], (1,), 0.2),
 (["IN", "DER", "MITTE:", "EIN", "ROTES", "X.", "MITTEN", "IM", "MEER."], (4, 5, 8), 0.2),
 (["„MORGEN", "FRÜH", "IST", "EBBE.", "DANN,", "ODER", "NIE.“"], (3, 5, 6), 0.3),
 (["FOLG", "MIR", "FÜR", "TAG", "9!"], (0, 1), 0.8),
])
s = ep.S
BREAK = s(1) + 0.5
per5 = ep.lens[5] / 9
T_X = s(5) + per5 * 4
FLY = [(R.uniform(-150, 150), R.uniform(-250, 0), R.uniform(0.6, 1.4), R.uniform(0, 6)) for _ in range(14)]

def frame(c, T):
    a = shake_at(T, [(BREAK, 0.6, 18), (T_X, 0.4, 10)]) + (4 if T < s(3) else 0)
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T < s(3):
        storm_bg(c, T)
        k_break = seg(T, BREAK, BREAK + 1.6)
        if k_break <= 0:
            c.save(); c.translate(540, 1215); c.rotate(math.sin(T * 14) * 0.03); c.scale(1.4, 1.4); c.translate(-540, -1215)
            hut(c, 540, 1215, 1); c.restore()
        else:
            for x0, y0, sp, rot in FLY:
                x = 540 + x0 + k_break * 1400 * sp; y = 1050 + y0 - math.sin(k_break * 3) * 200 * sp
                c.save(); c.translate(x, y); c.rotate(rot + k_break * 8 * sp)
                c.move_to(-90, 0); c.curve_to(-40, -50, 40, -50, 90, 0); c.curve_to(40, 30, -40, 30, -90, 0); fill(c, "#2e9e5b"); c.restore()
        rain(c, T, 1.0, 500)
        lightning(c, T, [0.6, BREAK - 0.1, s(2) + 0.4])
        cow = T > BREAK
        strichi(c, 220, 1320, 1.1, T, mouth="teeth" if cow else "o", look=(1, -0.5), arms=(1, 1) if cow else (0.3, 0.3), tilt=-0.1 if cow else 0)
        kumpel(c, 860, 1320, 1.1, T, mouth="teeth" if cow else "o", look=(-1, -0.5), arms=(1, 1) if cow else (0.3, 0.3), tilt=0.1 if cow else 0)
        burst(c, 540, 860, 150, "KRACH!", k=back(seg(T, BREAK, BREAK + 0.25)) * (1 - seg(T, BREAK + 1.2, BREAK + 1.5)), rot=-0.1)
        daytag(c, "NACHT 8")
    else:
        interior_bg(c, T, lamp=1)
        rain(c, T, 0.15, 200)
        strichi(c, 200, 1270, 1.05, T, mouth="o", eyes=1.2 if T > T_X else 1, look=(1, 0.2))
        kumpel(c, 450, 1270, 1.05, T, mouth="o" if T > s(4) else "sad", eyes=1.2 if T > T_X else 1, look=(1, 0.2))
        talk = (s(4) < T < s(5)) or (s(6) < T < s(7))
        kalle(c, 830, 1270, 1.25, T, mouth="o" if talk and int(T * 8) % 2 else "smile", look=(-1, 0.3),
              arms=(0.75 if T > s(3) + 1.8 else 0.3, 0.3))
        if s(3) + 1.8 < T < s(4) + 0.3:
            k = ease(seg(T, s(3) + 1.8, s(3) + 2.6))
            c.save(); c.translate(lerp(830, 680, k), lerp(1500, 1050, k)); c.rotate(-0.2)
            rrect(c, -50, -70, 100, 140, 10); fill(c, "#ead7a8"); c.restore()
        if T >= s(4) + 0.3:
            c.set_source_rgba(0, 0, 0, 0.45 * eout(seg(T, s(4) + 0.3, s(4) + 0.7))); c.paint()
            map_card(c, 540, 930, 1.25, T, s(4) + 0.3, xk=back(seg(T, T_X, T_X + 0.4)))
            if T > T_X: glow(c, 540 + 230 * 1.25, 930 - 90 * 1.25, 140, "#ff2a2a", 0.3 + 0.2 * math.sin(T * 8))
        if T > s(6):
            k = back(seg(T, s(6) + 0.4, s(6) + 0.7))
            c.save(); c.translate(540, 1420); c.scale(k, k)
            rrect(c, -380, -55, 760, 110, 55); fill(c, "#ffc21a")
            text(c, "EBBE: MORGEN 5 UHR", 0, 20, 50, "#111111", font="Archivo Black"); c.restore()
        daytag(c, "NACHT 8")
    fade_black(c, T, s(3))
    endcard(c, T, s(7) - 0.1, "Tag 9 kommt morgen")
    ep.subtitles(c, T)
    vignette(c, 0.5)

def sound(path):
    m = S.Mix(ep.dur)
    S.rain(m, 0, s(3) + 0.5, 0.45); S.wind(m, 0, s(3), 0.6); S.waves(m, 0, s(3), 0.4)
    S.thunder(m, 0.6, 1.0); S.thunder(m, BREAK - 0.1, 1.0); S.thunder(m, s(2) + 0.4, 0.8)
    S.hit(m, BREAK, 1.1); S.splash(m, BREAK + 0.1, 0.5)
    S.drone(m, 0, s(3), 0.3, 45)
    S.rain(m, s(3), ep.dur, 0.12); S.creak(m, s(3) + 0.2, 0.3)
    S.drone(m, s(3), ep.dur, 0.2, 55, rise=True)
    S.whoosh(m, s(4) + 0.3); S.sparkle(m, s(4) + 0.5)
    S.hit(m, T_X, 0.9); S.sting(m, T_X + 0.05)
    S.heartbeat(m, s(6), s(7)); S.pop(m, s(6) + 0.4, 0.3)
    S.hit(m, s(7) - 0.1, 0.9, 2.0, 40); S.endpad(m, s(7))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e8")
    else:
        render(frame, ep.dur, "out/e8_v.mp4"); sound("out/e8.wav")
        S.finish(ep, "out/e8.wav", "out/e8_v.mp4", "out/Insel Tag 8.mp4")
        print("dur", ep.dur)

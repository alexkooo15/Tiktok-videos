import sys, math
from islelib import *
import soundlib as S

ep = Ep("e9", [
 (["5", "UHR", "MORGENS.", "DAS", "MEER", "ZIEHT", "SICH", "ZURÜCK."], (0, 1, 5, 7), 0),
 (["UND", "TATSÄCHLICH:", "EIN", "PFAD", "AUS", "SAND", "FÜHRT", "HINAUS", "AUFS", "MEER."], (3, 5), 0.2),
 (["„IHR", "HABT", "10", "MINUTEN.", "DANN", "KOMMT", "DIE", "FLUT.“"], (2, 3, 7), 0.2),
 (["SIE", "RENNEN", "LOS.", "BIS", "ZUM", "ROTEN", "X."], (1, 5, 6), 0.2),
 (["„DA!", "DA", "IST", "EINE", "KISTE!“"], (4,), 0.4),
 (["DOCH", "SIE", "STECKT", "FEST", "IM", "SAND.", "UND", "DAS", "WASSER", "STEIGT."], (3, 8, 9), 0.2),
 (["FOLG", "MIR", "FÜR", "TAG", "10!"], (0, 1), 1.1),
])
s = ep.S

def secs_left(T):
    if T < s(2) + 1.5: return 600
    if T < s(5): return lerp(600, 95, ease(seg(T, s(2) + 1.5, s(5))))
    return lerp(95, 60, seg(T, s(5), s(6)))

def frame(c, T):
    a = shake_at(T, [(s(4), 0.4, 10), (s(5) + 1.2, 0.5, 10)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T < s(2):
        lowtide_bg(c, T, tide=0, path=ease(seg(T, s(0) + 1.0, s(1) + 2.5)))
        kalle(c, 170, 1500, 0.95, T, mouth="smile", look=(1, -0.5))
        strichi(c, 500, 1520, 0.95, T, mouth="o", eyes=1.2, look=(0, -0.6))
        kumpel(c, 860, 1500, 0.95, T, mouth="o" if T < s(1) + 1.5 else "big", look=(-0.3, -0.6))
        daytag(c, "TAG 9")
    elif T < s(3):
        lowtide_bg(c, T, tide=0, path=1)
        c.save(); c.translate(540, 1260); c.scale(1.6, 1.6); c.translate(-540, -1260)
        kalle(c, 540, 1260, 1.0, T, mouth="o" if int(T * 8) % 2 else "sad", look=(0, 0), arms=(0.3, 0.75))
        c.restore()
        k = back(seg(T, s(2) + 0.9, s(2) + 1.3))
        if k > 0:
            c.save(); c.translate(540, 720); c.scale(k, k); timer_card(c, 0, 0, secs_left(T)); c.restore()
        daytag(c, "TAG 9")
    else:
        run = ease(seg(T, s(3), s(4)))
        tide = 0.15 * seg(T, s(3), s(5)) + 0.55 * ease(seg(T, s(5) + 0.8, s(6)))
        c.save()
        z = 1 + 0.4 * run; c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
        lowtide_bg(c, T, tide=0, path=1)
        if T > s(4) - 0.5:
            cx, cy = 540, 1300
            c.move_to(cx - 60, cy + 40); c.line_to(cx + 60, cy + 160); c.move_to(cx + 60, cy + 40); c.line_to(cx - 60, cy + 160)
            c.set_line_width(14); c.set_source_rgba(0.85, 0.1, 0.1, 1); c.stroke()
            crate(c, cx, cy, 0.9, sunk=0.6)
        c.restore()
        lowtide_bg_tide = tide
        if tide > 0:
            wy = lerp(H + 50, 1150, tide)
            c.move_to(0, H)
            for x in range(0, W + 41, 40): c.line_to(x, wy + math.sin(x / 90 + T * 3) * 14)
            c.line_to(W, H); c.close_path(); fill(c, (0.18, 0.55, 0.7, 0.75))
        if T < s(4):
            for i, (fn, x0) in enumerate(((strichi, 420), (kumpel, 660))):
                y = lerp(1750, 1500, run); sc = lerp(1.0, 0.8, run); bob = abs(math.sin(T * 12 + i)) * 25
                fn(c, x0, y - bob, sc, T, mouth="teeth", look=(0, -1), arms=(0.3 + 0.3 * math.sin(T * 12 + i), 0.3 - 0.3 * math.sin(T * 12 + i)))
        else:
            pull = s(5) < T
            strichi(c, 330, 1520, 1.0, T, mouth="teeth" if pull else "o", eyes=1.2, look=(1, 0.6), arms=(0.4, 0.2 if pull else 0.4),
                    squash=0.06 * math.sin(T * 20) if pull else 0)
            kumpel(c, 760, 1520, 1.0, T, mouth="teeth" if pull else "big", look=(-1, 0.6), arms=(0.2 if pull else 0.4, 0.8 if not pull else 0.2),
                   squash=0.06 * math.sin(T * 20 + 1) if pull else 0)
            if pull:
                burst(c, 830, 1120, 110, "KLEMMT!", col="#fe2c55", tcol="#ffffff", k=back(seg(T, s(5) + 0.4, s(5) + 0.7)), rot=0.1, size=40)
        blink = 1 if secs_left(T) > 90 or int(T * 4) % 2 else 0.4
        timer_card(c, 540, 720, secs_left(T), col="#e5243f" if blink > 0.5 else "#5a1a20")
        daytag(c, "TAG 9")
    fade_black(c, T, s(2)); fade_black(c, T, s(3))
    endcard(c, T, s(6) - 0.1, "Tag 10 kommt morgen")
    ep.subtitles(c, T)
    vignette(c)

def sound(path):
    m = S.Mix(ep.dur)
    S.waves(m, 0, ep.dur, 0.3); S.melody(m, 0.2, s(2), 0.07, notes=(330, 392, 494, 392), step=0.5)
    S.sparkle(m, s(1) + 0.5)
    S.drone(m, s(2), ep.dur, 0.3, 50); S.hit(m, s(2) + 0.9, 0.8)
    S.ticks(m, s(2) + 1.3, s(6) - 0.2, 0.45, 0.5, 0.11)
    S.beat(m, s(3), s(5), 0.45, 140)
    for k in range(10): S.thud(m, s(3) + k * 0.25, 0.25)
    S.hit(m, s(4), 0.9); S.sparkle(m, s(4) + 0.1)
    S.riser(m, s(5), s(6) - s(5)); S.heartbeat(m, s(5), s(6), 0.7, 0.5, 0.3)
    S.splash(m, s(5) + 0.9, 0.5, 1.5)
    S.hit(m, s(6) - 0.1, 1.0, 2.0, 40); S.endpad(m, s(6))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e9")
    else:
        render(frame, ep.dur, "out/e9_v.mp4"); sound("out/e9.wav")
        S.finish(ep, "out/e9.wav", "out/e9_v.mp4", "out/Insel Tag 9.mp4")
        print("dur", ep.dur)

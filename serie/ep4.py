import sys, math
from islelib import *
import soundlib as S

ep = Ep("e4", [
 (["GEHT", "WEG.", "ABER", "WOHIN", "DENN?", "DAS", "HIER", "IST", "EINE", "INSEL."], (0, 1, 9), 0),
 (["„OKAY.", "ZEIT", "FÜR", "MEINE", "TASCHE.“"], (4,), 0.3),
 (["DREI", "DINGE", "HAT", "ER", "GERETTET:", "EIN", "SEIL.", "SEINE", "TAUCHERLAMPE.", "UND", "EINE", "LEUCHTPISTOLE."], (0, 1, 6, 8, 11), 0.2),
 (["„MIT", "GENAU", "EINEM", "SCHUSS.“"], (2, 3), 0.2),
 (["IN", "DER", "NACHT", "DANN:", "EIN", "LICHT", "AM", "HORIZONT.", "EIN", "SCHIFF!"], (5, 9), 0.6),
 (["„JETZT", "ODER", "NIE!", "SOLLEN", "WIR", "SCHIESSEN?“"], (0, 1, 2, 5), 0.2),
 (["IHR", "ENTSCHEIDET!", "SCHREIB", "JA", "ODER", "NEIN", "IN", "DIE", "KOMMENTARE."], (1, 3, 5, 8), 0.4),
 (["FOLG", "MIR,", "DAMIT", "DU", "TAG", "5", "NICHT", "VERPASST!"], (0, 1), 0.6),
])
s = ep.S
per2 = ep.lens[2] / 12
T_SEIL, T_LAMPE, T_PIST = s(2) + per2 * 5, s(2) + per2 * 7.5, s(2) + per2 * 10.5

def frame(c, T):
    a = shake_at(T, [(s(4), 0.4, 10), (s(6), 0.4, 10)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T < s(1):
        jungle_bg(c, T, dark=0.15)
        coconut(c, 540, 1240, 1.7, rot=-0.05, msg="GEHT WEG")
        strichi(c, 200, 1270, 1.1, T, mouth="sad", look=(1, 0.8))
        kumpel(c, 880, 1270, 1.1, T, mouth="o", look=(-1, 0.8), arms=(0.8 if T > s(0) + 1.4 else 0.3, 0.8 if T > s(0) + 1.4 else 0.3))
        daytag(c, "TAG 4")
    elif T < s(4):
        day_bg(c, T)
        open_ = ease(seg(T, s(1) + 0.8, s(1) + 1.4))
        strichi(c, 220, 1290, 1.15, T, mouth="o" if T > T_SEIL else "smile", look=(1, 0.3))
        kumpel(c, 860, 1290, 1.15, T, mouth="big", look=(-1, 0.3), arms=(0.6, 0.3))
        bag(c, 860 - 1.15 * 110, 1290 - 1.15 * 70, 0.9, open_=open_)
        item_card(c, T, T_SEIL, 220, 880, "Seil", draw_rope)
        item_card(c, T, T_LAMPE, 540, 820, "Taucherlampe", draw_flashlight)
        item_card(c, T, T_PIST, 860, 880, "Leuchtpistole", draw_flaregun)
        if T > s(3):
            k = back(seg(T, s(3), s(3) + 0.3))
            c.save(); c.translate(540, 1120); c.scale(k, k); c.translate(-540, -1120)
            counter(c, 540, 1120, "SCHÜSSE", 1, "#fe2c55", scale=0.7); c.restore()
        for t0 in (T_SEIL, T_LAMPE, T_PIST):
            if t0 < T < t0 + 0.5: sparkle(c, 540, 600, 40, math.sin(math.pi * seg(T, t0, t0 + 0.5)), "#ffc21a")
        daytag(c, "TAG 4")
    else:
        night_bg(c, T, moon=(160, 700))
        ship(c, 540, 985, 0.8, lights=1, t=T)
        if s(4) + 1.6 < T < s(6):
            glow(c, 540, 965, 160, "#ffe8a0", 0.25 + 0.15 * math.sin(T * 4))
        sand(c, "#4a4060")
        up = T > s(5)
        strichi(c, 250, 1300, 1.15, T, mouth="o", eyes=1.2, look=(1, -0.3))
        kumpel(c, 840, 1300, 1.15, T, mouth="o" if not up else "teeth", look=(0.3, -0.5), arms=(0.25, 1.0 if up else 0.4))
        flaregun_hand(c, 840 + 1.15 * (110 if up else 95), 1300 - 1.15 * (190 if up else 40), rot=-1.3 if up else -0.3)
        if T > s(4) + 1.6 and T < s(6):
            text(c, "!", 250, 1300 - 1.15 * 270, 160, "#ffcf5c", outline=14)
        if T >= s(6) - 0.1:
            c.set_source_rgba(0, 0, 0, 0.5 * eout(seg(T, s(6) - 0.1, s(6) + 0.3))); c.paint()
            poll(c, T, s(6), "SCHIESSEN?", ["JA", "NEIN"])
        daytag(c, "NACHT 4")
    fade_black(c, T, s(1)); fade_black(c, T, s(4))
    endcard(c, T, s(7) - 0.1, "Tag 5 kommt morgen")
    ep.subtitles(c, T)
    vignette(c)

def sound(path):
    m = S.Mix(ep.dur)
    S.jungle(m, 0, s(1)); S.drone(m, 0, s(1), 0.15)
    S.waves(m, s(1), s(4), 0.25); S.melody(m, s(1) + 0.3, s(3) + 1.5, 0.1)
    S.pop(m, s(1) + 0.9)
    for t0 in (T_SEIL, T_LAMPE, T_PIST): S.whoosh(m, t0); S.pop(m, t0 + 0.1, 0.35)
    S.sting(m, s(3) + 0.1, 0.25)
    S.waves(m, s(4), ep.dur, 0.3); S.crickets(m, s(4), ep.dur)
    S.drone(m, s(4), s(7), 0.3); S.horn(m, s(4) + 1.6, 0.2, 2.0)
    S.heartbeat(m, s(5), s(6) + 1.0); S.riser(m, s(5) - 0.5, 1.8)
    S.hit(m, s(6), 1.0); S.whoosh(m, s(6)); S.ticks(m, s(6) + 0.3, s(7) - 0.2)
    S.hit(m, s(7) - 0.1, 0.9, 2.0, 40); S.endpad(m, s(7))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e4")
    else:
        render(frame, ep.dur, "out/e4_v.mp4"); sound("out/e4.wav")
        S.finish(ep, "out/e4.wav", "out/e4_v.mp4", "out/Insel Tag 4.mp4")
        print("dur", ep.dur)

import sys, math
from islelib import *
import soundlib as S

ep = Ep("e3", [
 (["FUSSSPUREN", "IM", "SAND.", "UND", "SIE", "GEHÖREN", "KEINEM", "VON", "BEIDEN."], (0, 6), 0),
 (["SIE", "FOLGEN", "IHNEN,", "TIEF", "IN", "DEN", "DSCHUNGEL."], (6,), 0.2),
 (["„BRO,", "GUCK", "MAL.", "EINE", "FEUERSTELLE!“"], (4,), 0.2),
 (["STRICHI", "HÄLT", "DIE", "HAND", "DARÜBER.", "DIE", "ASCHE", "IST", "NOCH", "WARM."], (9,), 0.3),
 (["„DANN", "IST", "HIER", "JEMAND.", "GANZ", "IN", "DER", "NÄHE.“"], (3, 7), 0.2),
 (["PLÖTZLICH:", "EIN", "RASCHELN", "ÜBER", "IHNEN."], (0, 2), 0.5),
 (["EINE", "KOKOSNUSS", "FÄLLT", "DIREKT", "VOR", "IHRE", "FÜSSE.", "UND", "DARAUF", "STEHT:"], (1,), 0.2),
 (["GEHT", "WEG."], (0, 1), 0.7),
 (["FOLG", "MIR", "FÜR", "TAG", "4!"], (0, 1), 1.4),
])
s = ep.S
DROP = s(6) + 0.9

def frame(c, T):
    a = shake_at(T, [(DROP, 0.5, 20), (s(7), 0.5, 14)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T < s(1):
        z = 1 + 0.18 * ease(seg(T, 0, s(1)))
        c.save(); c.translate(540, 1500); c.scale(z, z); c.translate(-540, -1500)
        day_bg(c, T); footprints(c, 1, 300, 1800, 980, 1300, scale=1.2)
        strichi(c, 230, 1280, 1.15, T, mouth="o", look=(0.8, 1), eyes=1.2)
        kumpel(c, 880, 1270, 1.1, T, mouth="o", look=(-0.5, 1))
        c.restore(); daytag(c, "TAG 3")
    elif T < s(2):
        jungle_bg(c, T)
        k = seg(T, s(1), s(2))
        for i, (fn, x0) in enumerate(((strichi, -150), (kumpel, -420))):
            x = lerp(x0, x0 + 780, k); bob = abs(math.sin(T * 9 + i)) * 18
            fn(c, x, 1260 - bob, 1.1, T, mouth="o", look=(1, 0), arms=(0.3 + 0.2 * math.sin(T * 9), 0.3 - 0.2 * math.sin(T * 9)))
        daytag(c, "TAG 3")
    else:
        rustle = seg(T, s(5), s(5) + 0.3) * (1 - seg(T, DROP, DROP + 0.5))
        jungle_bg(c, T, dark=0.25 * seg(T, s(5), s(5) + 1), rustle=rustle)
        warm = 1 if T > s(3) else 0.4
        firepit(c, 540, 1340, T, warm=warm, smoke=1, s=1.6)
        look_up = s(5) < T < DROP
        hand = s(3) < T < s(4)
        strichi(c, 260, 1260, 1.15, T, mouth="o" if T > s(5) else ("smile" if T < s(3) else "o"),
                eyes=1.2 if T > s(5) else 1, look=(0, -1) if look_up else ((1, 0.8) if hand else (1, 0)),
                arms=(0.2, 0.15 if hand else 0.3))
        kumpel(c, 830, 1260, 1.1, T, mouth="o" if T > s(4) else "big", eyes=1.2 if T > s(5) else 1,
               look=(0, -1) if look_up else (-1, 0.3), arms=(0.75 if s(2) < T < s(3) else 0.3, 0.3))
        if s(3) < T < s(5):
            temp = int(lerp(18, 41, ease(seg(T, s(3) + 0.3, s(3) + 2.2))))
            counter(c, 620, 700, "ASCHE", temp, "#ff9a3a", unit="°C")
        if look_up:
            text(c, "?!", 540, 860, 150, "#ffcf5c", outline=14)
        if T >= s(6):
            fall = seg(T, s(6) + 0.3, DROP)
            cy = lerp(-150, 1290, fall ** 2) if T < DROP else 1290 - abs(math.sin((T - DROP) * 7)) * 60 * math.exp(-(T - DROP) * 3)
            coconut(c, 540, cy, 0.8, rot=T * 4 if T < DROP else 0.3)
            burst(c, 780, 1050, 120, "BONK!", k=back(seg(T, DROP, DROP + 0.25)) * (1 - seg(T, s(7) - 0.2, s(7))), rot=0.12)
        if T >= s(7) - 0.05:
            k = eout(seg(T, s(7) - 0.05, s(7) + 0.4))
            c.set_source_rgba(0, 0, 0, 0.7 * k); c.paint()
            coconut(c, 540, 1000, lerp(0.8, 3.2, k), rot=lerp(0.3, -0.05, k), msg="GEHT WEG")
        daytag(c, "TAG 3")
    fade_black(c, T, s(1)); fade_black(c, T, s(2))
    endcard(c, T, s(8) - 0.1, "Tag 4 kommt morgen")
    ep.subtitles(c, T)
    vignette(c)

def sound(path):
    m = S.Mix(ep.dur)
    S.waves(m, 0, s(1) + 0.3, 0.3); S.drone(m, 0, s(1), 0.15)
    S.jungle(m, s(1), s(7)); S.melody(m, s(1), s(3) - 0.3, 0.08, step=0.38)
    S.crickets(m, s(2), s(7))
    S.whoosh(m, s(2)); S.sparkle(m, s(3) + 0.4)
    S.drone(m, s(4), s(7) + 2.5, 0.3, 50)
    S.heartbeat(m, s(5), DROP)
    S.riser(m, s(5), DROP - s(5))
    S.wind(m, s(5), DROP, 0.25)
    S.thud(m, DROP, 1.0); S.hit(m, DROP, 0.9); S.boing(m, DROP + 0.05, 0.3)
    S.hit(m, s(7), 1.1); S.sting(m, s(7) + 0.05)
    S.hit(m, s(8) - 0.1, 0.9, 2.0, 40); S.endpad(m, s(8))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e3")
    else:
        render(frame, ep.dur, "out/e3_v.mp4"); sound("out/e3.wav")
        S.finish(ep, "out/e3.wav", "out/e3_v.mp4", "out/Insel Tag 3.mp4")
        print("dur", ep.dur)

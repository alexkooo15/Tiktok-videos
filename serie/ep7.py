import sys, math
from islelib import *
import soundlib as S

ep = Ep("e7", [
 (["HINTER", "IHNEN", "STEHT", "EIN", "ALTER", "MANN", "MIT", "LANGEM", "BART."], (4, 5, 8), 0),
 (["„IHR", "HABT", "MEINE", "RUHE", "GESTÖRT.“"], (3, 4), 0.2),
 (["DAS", "IST", "KALLE.", "SEIT", "ZWEI", "JAHREN", "ALLEIN", "AUF", "DIESER", "INSEL."], (2, 4, 5, 6), 0.2),
 (["„WARUM", "BIST", "DU", "NIE", "VON", "HIER", "WEG?“"], (3,), 0.2),
 (["„WEIL", "ES", "NUR", "EINEN", "WEG", "GIBT.", "BEI", "EBBE", "TAUCHT", "IM", "MEER", "EIN", "PFAD", "AUF.“"], (3, 4, 7, 12), 0.2),
 (["„ABER", "KEINER,", "DER", "IHN", "GEGANGEN", "IST,", "KAM", "JE", "ZURÜCK.“"], (1, 8), 0.4),
 (["WÜRDEST", "DU", "DEN", "PFAD", "GEHEN?", "SCHREIB’S", "IN", "DIE", "KOMMENTARE."], (3, 4, 8), 0.4),
 (["FOLG", "MIR", "FÜR", "TAG", "8!"], (0, 1), 0.7),
])
s = ep.S
per4 = ep.lens[4] / 14
T_PATH = s(4) + per4 * 6

def table(c):
    rrect(c, 140, 1180, 800, 50, 10); fill(c, "#6b4423"); c.rectangle(200, 1230, 40, 300); fill(c, "#4a2e18"); c.rectangle(840, 1230, 40, 300); fill(c, "#4a2e18")

FOG = [(R.uniform(0, 1080), R.uniform(850, 1100), R.uniform(80, 200)) for _ in range(18)]

def frame(c, T):
    a = shake_at(T, [(s(0) + 0.1, 0.4, 12), (s(5) + ep.lens[5] - 0.5, 0.5, 12)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T < T_PATH:
        interior_bg(c, T)
        table(c)
        turn = ease(seg(T, s(0), s(0) + 0.6))
        strichi(c, 200, 1250, 1.05, T, mouth="o", eyes=1.25 if T < s(2) else 1, look=(1, -0.2))
        kumpel(c, 470, 1250, 1.05, T, mouth="o" if T < s(3) else "smile", eyes=1.2 if T < s(2) else 1, look=(1, -0.2),
               arms=(0.3, 0.7) if s(3) < T < s(4) else (0.3, 0.3))
        talk = (s(1) < T < s(2)) or (s(4) < T)
        kalle(c, lerp(1250, 830, turn), 1250, 1.3, T, mouth="o" if talk and int(T * 8) % 2 else ("sad" if T < s(2) else "smile"),
              look=(-1, 0), arms=(0.3, 0.3))
        if s(2) < T < s(3) + 0.5:
            k = back(seg(T, s(2), s(2) + 0.4))
            c.save(); c.translate(830, 720); c.scale(k, k)
            rrect(c, -150, -55, 300, 110, 55); fill(c, "#ffc21a"); text(c, "KALLE", 0, 22, 66, "#111111", font="Archivo Black"); c.restore()
            counter(c, 330, 780, "TAGE ALLEIN", 731, "#ffc21a", scale=0.55)
        daytag(c, "TAG 7")
    elif T < s(6):
        lowtide_bg(c, T, tide=0, path=ease(seg(T, T_PATH, T_PATH + 1.5)))
        dark = seg(T, s(5), s(5) + 1.0)
        if dark > 0:
            c.set_source_rgba(0.05, 0.05, 0.12, 0.6 * dark); c.paint()
            for fx, fy, fr in FOG:
                glow(c, (fx + T * 30) % 1200 - 60, fy, fr, "#dfe6f0", 0.35 * dark)
            for i in range(5):
                footprints(c, 1, 540, 1880, 540, 980, n=8, scale=0.8, col=(0.25, 0.18, 0.1))
                break
            text(c, "?", 540, 900, 220, "#fe2c55", outline=16) if T > s(5) + ep.lens[5] - 0.6 else None
        else:
            k = back(seg(T, T_PATH + 0.8, T_PATH + 1.1))
            if k > 0:
                c.save(); c.translate(540, 1300); c.scale(k, k)
                rrect(c, -150, -55, 300, 110, 55); fill(c, "#ffc21a"); text(c, "PFAD", 0, 22, 66, "#111111", font="Archivo Black"); c.restore()
        daytag(c, "TAG 7")
    else:
        lowtide_bg(c, T, tide=0, path=1)
        c.set_source_rgba(0.05, 0.05, 0.12, 0.65); c.paint()
        poll(c, T, s(6), "WÜRDEST DU GEHEN?", ["JA, SOFORT", "NIEMALS"])
        daytag(c, "TAG 7")
    fade_black(c, T, T_PATH); fade_black(c, T, s(6))
    endcard(c, T, s(7) - 0.1, "Tag 8 kommt morgen")
    ep.subtitles(c, T)
    vignette(c)

def sound(path):
    m = S.Mix(ep.dur)
    S.hit(m, s(0) + 0.1, 0.8); S.creak(m, s(0), 0.4); S.drone(m, 0, T_PATH, 0.25, 55, rise=False)
    S.sting(m, s(1) + 0.2, 0.2); S.pop(m, s(2), 0.3); S.ticks(m, s(2) + 0.3, s(3), 0.2, 0.2, 0.15)
    S.melody(m, s(3), T_PATH, 0.06, notes=(330, 392, 440, 392), step=0.5)
    S.whoosh(m, T_PATH); S.waves(m, T_PATH, ep.dur, 0.3); S.sparkle(m, T_PATH + 0.8)
    S.drone(m, s(5), ep.dur, 0.35, 45); S.wind(m, s(5), s(6) + 0.5, 0.3); S.heartbeat(m, s(5), s(6))
    S.hit(m, s(5) + ep.lens[5] - 0.5, 1.0); S.sting(m, s(5) + ep.lens[5] - 0.45)
    S.hit(m, s(6), 0.7); S.whoosh(m, s(6)); S.ticks(m, s(6) + 0.3, s(7) - 0.2)
    S.hit(m, s(7) - 0.1, 0.9, 2.0, 40); S.endpad(m, s(7))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e7")
    else:
        render(frame, ep.dur, "out/e7_v.mp4"); sound("out/e7.wav")
        S.finish(ep, "out/e7.wav", "out/e7_v.mp4", "out/Insel Tag 7.mp4")
        print("dur", ep.dur)

import sys, math
from islelib import *
import soundlib as S

ep = Ep("e11", [
 (["„HALLO?", "HÖRT", "UNS", "JEMAND?", "WIR", "SIND", "GESTRANDET!“"], (0, 6), 0),
 (["EINE", "STIMME", "ANTWORTET.", "EIN", "RETTUNGSBOOT", "IST", "IN", "DER", "NÄHE."], (2, 4), 0.7),
 (["ES", "KOMMT", "MORGEN.", "ABER", "ES", "HAT", "NUR", "PLATZ", "FÜR", "ZWEI."], (2, 6, 9), 0.2),
 (["„DREI", "LEUTE.", "ZWEI", "PLÄTZE.“"], (0, 2), 0.4),
 (["WER", "SOLL", "BLEIBEN?", "STRICHI,", "SEIN", "KUMPEL,", "ODER", "KALLE?", "SCHREIB’S", "IN", "DIE", "KOMMENTARE!"], (0, 2, 3, 5, 7), 0.3),
 (["FOLG", "MIR", "FÜR", "DAS", "FINALE", "AN", "TAG", "12!"], (4,), 0.7),
])
s = ep.S

def seat(c, x, y, filled):
    rrect(c, x - 55, y - 40, 110, 90, 16); fill(c, "#e8eef7" if filled else (1, 1, 1, 0.25))
    c.set_line_width(6); rrect(c, x - 55, y - 40, 110, 90, 16); c.set_source_rgba(*LINE); c.stroke()
    rrect(c, x - 55, y - 110, 110, 70, 16); fill(c, "#e8eef7" if filled else (1, 1, 1, 0.25))

def frame(c, T):
    a = shake_at(T, [(s(3), 0.4, 12)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    night_bg(c, T, moon=(880, 560))
    sand(c, "#4a4060")
    firepit(c, 540, 1450, T, warm=1, smoke=0.6, s=1.3)
    glow(c, 540, 1350, 520, "#ff9a3a", 0.25)
    talking = T < s(1)
    strichi(c, 220, 1330, 1.05, T, mouth="o", look=(1, 0), eyes=1.2 if T > s(3) else 1)
    kalle(c, 860, 1330, 1.1, T, mouth="o" if s(3) < T < s(4) and int(T * 8) % 2 else "sad" if T > s(2) else "smile", look=(-1, 0))
    kumpel(c, 540, 1180, 1.0, T, mouth="o" if talking and int(T * 8) % 2 else ("big" if T < s(2) else "sad"), look=(0, 0.6), arms=(0.75, 0.75))
    radio(c, 540, 1250, 0.55, T, on=1.0 if T > s(1) - 0.6 else 0.3)
    if s(1) - 0.6 < T < s(2):
        glow(c, 540, 1150, 300, "#7dff8a", 0.2 + 0.1 * math.sin(T * 8))
    if s(1) + 1.2 < T < s(2) + 0.4:
        k = back(seg(T, s(1) + 1.2, s(1) + 1.6))
        c.save(); c.translate(540, 720); c.scale(k, k); boat(c, 0, 0, 0.8, T); c.restore()
    if s(2) < T < s(4):
        c.set_source_rgba(0, 0, 0, 0.5 * eout(seg(T, s(2), s(2) + 0.3))); c.paint()
        k = back(seg(T, s(2) + 0.3, s(2) + 0.7))
        c.save(); c.translate(540, 800); c.scale(k, k)
        rrect(c, -360, -200, 720, 400, 40); fill(c, (0.08, 0.1, 0.16, 0.95))
        text(c, "PLÄTZE IM BOOT", 0, -130, 50, "#ffffff", font="Archivo Black")
        seat(c, -120, 40, True); seat(c, 120, 40, True)

        c.restore()
        if T > s(3):
            k3 = back(seg(T, s(3) + 0.2, s(3) + 0.5))
            c.save(); c.translate(540, 1150); c.scale(k3, k3)
            rrect(c, -320, -55, 640, 110, 55); fill(c, "#fe2c55")
            text(c, "3 LEUTE · 2 PLÄTZE", 0, 20, 50, "#ffffff", font="Archivo Black"); c.restore()
    if T >= s(4) - 0.1:
        c.set_source_rgba(0, 0, 0, 0.55 * eout(seg(T, s(4) - 0.1, s(4) + 0.3))); c.paint()
        poll(c, T, s(4), "WER BLEIBT?", ["STRICHI", "KUMPEL", "KALLE"])
    daytag(c, "NACHT 11")
    endcard(c, T, s(5) - 0.1, "Das Finale kommt morgen")
    ep.subtitles(c, T)
    vignette(c, 0.5)

def sound(path):
    m = S.Mix(ep.dur)
    S.waves(m, 0, ep.dur, 0.25); S.crickets(m, 0, ep.dur)
    n = int(ep.dur * S.SR); crack = S.tile(S.tex("fire", 3000, 2.0), n) * (S.rng.random(n) > 0.995)
    m.add(crack, 0, 0.6)
    S.static(m, 0.0, s(1) + 0.2, 0.18); S.static(m, s(1) - 0.6, 0.6, 0.4)
    S.sparkle(m, s(1) + 1.2); S.melody(m, s(1), s(2), 0.07, notes=(392, 494, 587, 659), step=0.4)
    S.drone(m, s(2), ep.dur, 0.3, 48); S.sad(m, s(2) + ep.lens[2] - 0.6, 0.18)
    S.hit(m, s(3), 1.0); S.sting(m, s(3) + 0.05); S.heartbeat(m, s(3), s(5) - 0.2)
    S.hit(m, s(4), 0.7); S.whoosh(m, s(4)); S.ticks(m, s(4) + 0.3, s(5) - 0.2)
    S.hit(m, s(5) - 0.1, 0.9, 2.0, 40); S.endpad(m, s(5))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e11")
    else:
        render(frame, ep.dur, "out/e11_v.mp4"); sound("out/e11.wav")
        S.finish(ep, "out/e11.wav", "out/e11_v.mp4", "out/Insel Tag 11.mp4")
        print("dur", ep.dur)

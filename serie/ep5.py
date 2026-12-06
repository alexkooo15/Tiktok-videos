import sys, math
from islelib import *
import soundlib as S

ep = Ep("e5", [
 (["IHR", "HABT", "ENTSCHIEDEN:", "SIE", "SCHIESSEN!"], (2, 4), 0),
 (["„DREI.", "ZWEI.", "EINS.“"], (0, 1, 2), 0.3),
 (["DER", "HIMMEL", "LEUCHTET", "ROT.", "DAS", "SCHIFF", "WIRD", "LANGSAMER,"], (3, 7), 1.3),
 (["UND", "DREHT", "AB."], (1, 2), 0.3),
 (["„NEIN,", "NEIN,", "NEIN!", "HIER", "SIND", "WIR!", "HIER!“"], (3, 5), 0.2),
 (["DOCH", "DAS", "ROTE", "LICHT", "ZEIGT", "NOCH", "ETWAS", "ANDERES."], (2, 3, 7), 0.4),
 (["OBEN", "AUF", "DER", "KLIPPE", "STEHT", "JEMAND.", "UND", "BEOBACHTET", "SIE."], (3, 5, 7), 0.2),
 (["FOLG", "MIR", "FÜR", "TAG", "6!"], (0, 1), 1.1),
])
s = ep.S
SHOT = ep.E(1) + 0.15

def frame(c, T):
    a = shake_at(T, [(SHOT, 0.5, 16), (s(6), 0.5, 14)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T >= s(5):
        zoom = 1 + 0.45 * ease(seg(T, s(6), s(6) + 2.6))
        c.save(); c.translate(760, 900); c.scale(zoom, zoom); c.translate(-760, -900)
        night_bg(c, T, moon=None)
        g = cairo.LinearGradient(0, 0, 0, 1200)
        g.add_color_stop_rgba(0, 0.9, 0.1, 0.05, 0.55); g.add_color_stop_rgba(1, 0.9, 0.2, 0.1, 0.15)
        c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
        glow(c, 300, 200, 260, "#ff3a2a", 0.6)
        c.save(); c.translate(760, 980); c.scale(1.7, 1.7); cliff_watcher(c, 0, 0, a=1); c.restore()
        ship(c, 200, 1000, 0.35, lights=0.3, t=T)
        c.restore()
        fade_black(c, T, s(5))
    else:
        c.save()
        night_bg(c, T, moon=None)
        red = seg(T, SHOT + 0.5, SHOT + 1.2)
        if red > 0:
            g = cairo.LinearGradient(0, 0, 0, 1200)
            g.add_color_stop_rgba(0, 0.9, 0.1, 0.05, 0.55 * red); g.add_color_stop_rgba(1, 0.9, 0.2, 0.1, 0.15 * red)
            c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
        turn = ease(seg(T, s(3), s(3) + 3.0))
        ship(c, lerp(540, 980, turn), 985 - turn * 10, lerp(0.8, 0.45, turn), lights=1 - 0.7 * turn, t=T)
        if T > SHOT: flare_arc(c, 840 + 1.15 * 110, 1300 - 1.15 * 190, seg(T, SHOT, SHOT + 1.3), T)
        sand(c, "#4a4060")
        wave = s(4) < T < s(5)
        jump = abs(math.sin((T - s(4)) * 7)) * 70 if wave else 0
        strichi(c, 250, 1300, 1.15, T, mouth="o" if T < s(3) else "sad", look=(1, -0.6), arms=(0.25, 0.25) if not wave else (1, 1))
        kumpel(c, 840, 1300 - jump, 1.15, T, mouth="teeth" if T < SHOT else ("big" if T < s(3) else "teeth"),
               look=(-0.2, -0.8), arms=(0.25, 1.0) if T < s(3) else ((1, 1) if wave else (0.3, 0.3)))
        if T < s(3): flaregun_hand(c, 840 + 1.15 * 110, 1300 - 1.15 * 190, rot=-1.3)
        if wave: text(c, "HIER!", 840, 900, 90, "#ffffff", outline=12)
        c.restore()
    if s(1) <= T < SHOT:
        per = ep.lens[1] / 3
        n = 3 - min(2, int((T - s(1)) / per))
        counter(c, 540, 720, "COUNTDOWN", n, "#fe2c55", scale=0.8)
    if SHOT < T < SHOT + 0.9:
        burst(c, 540, 760, 150, "PENG!", k=back(seg(T, SHOT, SHOT + 0.2)) * (1 - seg(T, SHOT + 0.6, SHOT + 0.9)), rot=-0.1)
    if T > s(6) + 0.6:
        k = back(seg(T, s(6) + 0.6, s(6) + 0.9))
        c.save(); c.translate(380, 1300); c.scale(k, k)
        text(c, "?!", 0, 0, 170, "#fe2c55", outline=14); c.restore()
    daytag(c, "NACHT 5")
    endcard(c, T, s(7) - 0.1, "Tag 6 kommt morgen")
    ep.subtitles(c, T)
    vignette(c, 0.5)

def sound(path):
    m = S.Mix(ep.dur)
    S.waves(m, 0, ep.dur, 0.3); S.crickets(m, 0, SHOT)
    S.drone(m, 0, SHOT, 0.3); S.heartbeat(m, 0.2, SHOT, 0.7, 0.6, 0.3)
    per = ep.lens[1] / 3
    for i in range(3): S.pop(m, s(1) + i * per, 0.4)
    S.riser(m, s(1), SHOT - s(1) + 0.1)
    S.flare_shot(m, SHOT, 1.0)
    S.horn(m, s(2) + 1.0, 0.18, 2.5); S.sad(m, s(3) + 0.2)
    S.drone(m, s(4), ep.dur, 0.3, 48)
    S.wind(m, s(5), s(7), 0.25)
    S.hit(m, s(6), 1.1); S.sting(m, s(6) + 0.05)
    S.ticks(m, s(6) + 0.5, s(7) - 0.2)
    S.hit(m, s(7) - 0.1, 0.9, 2.0, 40); S.endpad(m, s(7))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e5")
    else:
        render(frame, ep.dur, "out/e5_v.mp4"); sound("out/e5.wav")
        S.finish(ep, "out/e5.wav", "out/e5_v.mp4", "out/Insel Tag 5.mp4")
        print("dur", ep.dur)

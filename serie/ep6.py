import sys, math
from islelib import *
import soundlib as S

ep = Ep("e6", [
 (["WER", "STAND", "DA", "OBEN", "AUF", "DER", "KLIPPE?"], (0, 6), 0),
 (["AM", "MORGEN", "KLETTERN", "DIE", "BEIDEN", "HINAUF."], (2,), 0.3),
 (["„ALTER!", "DA", "OBEN", "IST", "EINE", "HÜTTE!“"], (0, 5), 0.2),
 (["GEBAUT", "AUS", "TEILEN", "EINES", "ALTEN", "SCHIFFS.", "UND", "DRINNEN", "LIEGT", "EIN", "TAGEBUCH."], (5, 10), 0.2),
 (["STRICHI", "SCHLÄGT", "DIE", "LETZTE", "SEITE", "AUF.", "TAG", "731."], (6, 7), 0.3),
 (["„731?!", "DAS", "SIND", "ZWEI", "JAHRE!“"], (0, 3, 4), 0.2),
 (["DANN", "KNARRT", "HINTER", "IHNEN", "DER", "BODEN."], (1,), 0.6),
 (["FOLG", "MIR", "FÜR", "TAG", "7!"], (0, 1), 1.1),
])
s = ep.S

CRACKS = [(R.uniform(0, 1080), R.uniform(0, 1920), R.uniform(40, 140), R.uniform(0, 3)) for _ in range(30)]
def rockwall(c, t, off):
    c.set_source_rgba(*hexc("#8a7a68")); c.paint()
    for x, y, l, a in CRACKS:
        yy = (y + off) % 2100 - 100
        c.move_to(x, yy); c.line_to(x + math.cos(a) * l, yy + math.sin(a) * l); c.set_line_width(5); c.set_source_rgba(0.35, 0.3, 0.25, 1); c.stroke()
    c.move_to(540, 0); c.line_to(540, H); c.set_line_width(10); c.set_source_rgba(*hexc("#c49a5a")); c.stroke()

def table(c):
    rrect(c, 140, 1180, 800, 50, 10); fill(c, "#6b4423"); c.rectangle(200, 1230, 40, 300); fill(c, "#4a2e18"); c.rectangle(840, 1230, 40, 300); fill(c, "#4a2e18")

def frame(c, T):
    a = shake_at(T, [(s(6), 0.5, 12), (s(4) + ep.lens[4] - 0.3, 0.4, 10)])
    if a: c.translate(math.sin(T * 91) * a, math.cos(T * 73) * a)
    if T < s(1):
        night_bg(c, T, moon=(200, 500))
        c.save(); c.translate(760, 980); c.scale(1.7, 1.7); cliff_watcher(c, 0, 0); c.restore()
        daytag(c, "NACHT 5")
    elif T < s(2):
        k = seg(T, s(1), s(2))
        rockwall(c, T, k * 700)
        for i, (fn, yo) in enumerate(((strichi, 0), (kumpel, 420))):
            y = 1150 + yo - k * 180 + math.sin(T * 6 + i) * 10
            fn(c, 540 + (60 if i else -60), y, 1.0, T, mouth="teeth", look=(0, -1), arms=(0.9 + 0.1 * math.sin(T * 8 + i), 0.9 - 0.1 * math.sin(T * 8 + i)))
        daytag(c, "TAG 6")
    elif T < s(3):
        cliff_bg(c, T)
        k = back(seg(T, s(2), s(2) + 0.6))
        c.save(); c.translate(560, 1180); c.scale(k, k); shack(c, 0, 0, 1.2); c.restore()
        strichi(c, 160, 1360, 0.95, T, mouth="o", eyes=1.2, look=(1, -0.3))
        kumpel(c, 930, 1340, 0.95, T, mouth="big", look=(-1, -0.3), arms=(0.9, 0.3))
        daytag(c, "TAG 6")
    elif T < s(6):
        interior_bg(c, T)
        table(c)
        strichi(c, 220, 1250, 1.1, T, mouth="o", eyes=1.2 if T > s(5) else 1, look=(1, 0.6), arms=(0.2, 0.5))
        kumpel(c, 860, 1250, 1.1, T, mouth="o" if T < s(5) else "teeth", eyes=1.25 if T > s(5) else 1, look=(-1, 0.6), arms=(0.3, 0.3) if T < s(5) else (1, 1))
        rrect(c, 470, 1140, 140, 40, 6); fill(c, "#8a2a1a")
        if T >= s(4):
            per = ep.lens[4] / 8
            n = int(lerp(1, 731, ease(seg(T, s(4) + per * 2, s(4) + per * 7.5))))
            c.set_source_rgba(0, 0, 0, 0.45 * eout(seg(T, s(4), s(4) + 0.3))); c.paint()
            diary(c, 540, 860, 1.25, T, s(4), n)
        if T > s(5):
            burst(c, 540, 1350, 130, "2 JAHRE!", col="#fe2c55", tcol="#ffffff", k=back(seg(T, s(5) + 0.4, s(5) + 0.7)), rot=0.08, size=50)
        daytag(c, "TAG 6")
    else:
        interior_bg(c, T, lamp=0.5)
        table(c)
        k = ease(seg(T, s(6) + 0.2, s(6) + 2.0))
        c.push_group()
        c.save(); c.translate(lerp(1450, 1000, k), 1150); c.scale(3.0, 3.0)
        kalle(c, 0, 0, 1.0, T, eyes=0.0, mouth="sleep")
        c.restore()
        c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(0.02, 0.01, 0.02, 0.96); c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source(); c.paint()
        c.set_source_rgba(0, 0, 0, 0.35); c.paint()
        strichi(c, 220, 1250, 1.1, T, mouth="o", eyes=1.3, look=(1, 0))
        kumpel(c, 560, 1250, 1.1, T, mouth="o", eyes=1.3, look=(1, 0))
        text(c, "!", 220, 1250 - 1.1 * 270, 150, "#fe2c55", outline=12)
        text(c, "!", 560, 1250 - 1.1 * 270, 150, "#fe2c55", outline=12)
        daytag(c, "TAG 6")
    fade_black(c, T, s(1)); fade_black(c, T, s(2)); fade_black(c, T, s(3)); fade_black(c, T, s(6))
    endcard(c, T, s(7) - 0.1, "Tag 7 kommt morgen")
    ep.subtitles(c, T)
    vignette(c)

def sound(path):
    m = S.Mix(ep.dur)
    S.waves(m, 0, s(1), 0.3); S.drone(m, 0, s(1) + 0.5, 0.25, 48); S.wind(m, 0, s(1), 0.2)
    S.wind(m, s(1), s(3), 0.35)
    for k in range(6): S.thud(m, s(1) + k * 0.35, 0.3)
    S.hit(m, s(2), 0.6); S.sparkle(m, s(2) + 0.2)
    S.creak(m, s(3), 0.25); S.drone(m, s(3), s(6), 0.2, 60)
    per = ep.lens[4] / 8
    S.riser(m, s(4) + per * 2, per * 5.5)
    for i in range(24): S.pop(m, s(4) + per * 2 + i * per * 5.5 / 24, 0.12)
    S.hit(m, s(4) + per * 7.5, 0.9); S.sting(m, s(5) + 0.4)
    S.creak(m, s(6) + 0.1, 0.8); S.heartbeat(m, s(6) + 0.3, s(7)); S.drone(m, s(6), ep.dur, 0.3, 45)
    S.hit(m, s(7) - 0.1, 0.9, 2.0, 40); S.endpad(m, s(7))
    m.save(path)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        render(frame, ep.dur, None, only=[float(x) for x in sys.argv[2:]], prefix="out/e6")
    else:
        render(frame, ep.dur, "out/e6_v.mp4"); sound("out/e6.wav")
        S.finish(ep, "out/e6.wav", "out/e6_v.mp4", "out/Insel Tag 6.mp4")
        print("dur", ep.dur)

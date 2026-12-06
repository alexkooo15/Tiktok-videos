"""Sound design helpers for the series: ambiences, sfx events, music beds, final mix + mux."""
import numpy as np, wave, subprocess, os

SR = 44100
rng = np.random.default_rng(9)

class Mix:
    def __init__(self, dur):
        self.n = int(dur * SR); self.out = np.zeros(self.n); self.dur = dur
    def add(self, sig, t0, g=1.0):
        i = int(t0 * SR)
        if i < 0: sig = sig[-i:]; i = 0
        if i >= self.n: return
        j = min(self.n, i + len(sig)); self.out[i:j] += sig[:j - i] * g
    def save(self, path):
        o = self.out / (np.max(np.abs(self.out)) + 1e-9) * 0.9
        f = int(0.3 * SR); o[-f:] *= np.linspace(1, 0, f)
        with wave.open(path, "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype(np.int16).tobytes())

def lp(x, f):
    a = 1 - np.exp(-2 * np.pi * f / SR)
    # fast one-pole via cumulative trick (approx with scipy-free loop in chunks)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def noise(d): return rng.standard_normal(int(d * SR))
def env_fade(n, fi, fo):
    e = np.ones(n); a = int(fi * SR); b = int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if b: e[-b:] = np.linspace(1, 0, b)
    return e
def tone(f, d, r=0.25, a=0.005, h=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + h * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / a) * np.exp(-t / r)

# --- cached textures (lp loop is slow, so pre-make a few seconds and tile) ---
_cache = {}
def tex(name, f, secs=4.0):
    if name not in _cache: _cache[name] = lp(noise(secs), f)
    return _cache[name]
def tile(x, n):
    return np.tile(x, n // len(x) + 1)[:n]

def waves(m, t0, t1, g=0.35, f=500):
    n = int((t1 - t0) * SR); x = tile(tex(f"w{f}", f), n); t = np.arange(n) / SR
    m.add(x * (0.5 + 0.5 * np.sin(2 * np.pi * t / 3.8)) * env_fade(n, 0.4, 0.4), t0, g)
def wind(m, t0, t1, g=0.4):
    n = int((t1 - t0) * SR); x = tile(tex("wind", 450), n); t = np.arange(n) / SR
    m.add(x * (0.5 + 0.5 * np.sin(2 * np.pi * t / 2.7)) * env_fade(n, 0.6, 0.6) * 2, t0, g)
def rain(m, t0, t1, g=0.35):
    n = int((t1 - t0) * SR); x = tile(tex("rain", 2500), n)
    m.add(x * env_fade(n, 0.5, 0.5), t0, g)
def jungle(m, t0, t1, g=0.12):
    tt = t0
    while tt < t1 - 0.3:
        m.add(tone(rng.uniform(1800, 3200), 0.08, r=0.03, h=0), tt, g); tt += rng.uniform(0.15, 0.6)
    waves(m, t0, t1, 0.12, 900)
def crickets(m, t0, t1, g=0.05):
    tt = t0
    while tt < t1: m.add(tone(4200, 0.04, r=0.01, h=0), tt, g); tt += 0.17 + (int(tt * 10) % 3) * 0.03
def drone(m, t0, t1, g=0.3, f=55, rise=True):
    n = int((t1 - t0) * SR); t = np.arange(n) / SR
    m.add((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.minimum(1, t / 1.2) * ((0.4 + 0.6 * t / (t1 - t0)) if rise else 1) * env_fade(n, 0, 0.3), t0, g)
def heartbeat(m, t0, t1, g=0.7, start_gap=0.8, min_gap=0.32):
    tb = t0; gap = start_gap; th = tex("hb", 120, 0.2)
    k = th * 6 * np.exp(-np.arange(len(th)) / SR * 25)
    while tb < t1:
        m.add(k, tb, g); m.add(k, tb + 0.16, g * 0.8); tb += gap; gap = max(min_gap, gap * 0.9)
def ticks(m, t0, t1, g=0.4, start_gap=0.5, min_gap=0.12):
    tb = t0; gap = start_gap
    while tb < t1:
        m.add(tone(2000, 0.03, r=0.008, h=0), tb, g); tb += gap; gap = max(min_gap, gap * 0.93)
def riser(m, t0, d, g=0.55):
    n = int(d * SR); t = np.arange(n) / SR
    m.add(tile(tex("riser", 1800), n) * (t / d) ** 2, t0, g)
def hit(m, t0, g=1.0, d=1.2, f=45):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * np.cumsum(f + 120 * np.exp(-t * 18)) / SR) * np.exp(-t * 3) * 1.2 + tile(tex("hit", 300), n) * 3 * np.exp(-t * 6)
    m.add(s, t0, g)
def whoosh(m, t0, g=0.8, d=0.35):
    n = int(d * SR); m.add(tile(tex("wh", 2500), n) * np.sin(np.pi * np.arange(n) / n) ** 2, t0 - 0.12, g)
def boing(m, t0, g=0.35):
    n = int(0.35 * SR); t = np.arange(n) / SR
    m.add(np.sin(2 * np.pi * np.cumsum(220 + 600 * t / 0.35) / SR) * np.exp(-t * 6), t0, g)
def sad(m, t0, g=0.22):
    for i, f in enumerate([392, 370, 349, 311]): m.add(tone(f, 0.6 if i < 3 else 1.2, r=0.3 if i < 3 else 0.7, a=0.03, h=0.6), t0 + i * 0.32, g)
def win(m, t0, g=0.25):
    for j, f in enumerate([523, 659, 784, 1047]): m.add(tone(f, 0.8, r=0.35), t0 + j * 0.09, g)
def sparkle(m, t0, g=0.15):
    for j, f in enumerate([1319, 1568, 1976, 2349]): m.add(tone(f, 1.2, r=0.5, a=0.04, h=0), t0 + j * 0.12, g)
def sting(m, t0, g=0.35):
    m.add(tone(220, 1.2, r=0.5, h=1.0) + tone(233, 1.2, r=0.5, h=1.0), t0, g)
def thunder(m, t0, g=0.9):
    n = int(2.0 * SR); m.add(tile(tex("th", 200), n) * 4 * np.exp(-np.arange(n) / SR * 2.5), t0, g)
def thud(m, t0, g=0.8):
    n = int(0.3 * SR); m.add(tile(tex("thud", 150), n) * 5 * np.exp(-np.arange(n) / SR * 18), t0, g)
def splash(m, t0, g=0.6, d=0.8):
    n = int(d * SR); m.add(tile(tex("spl", 3000), n) * np.exp(-np.arange(n) / SR * 4), t0, g)
def static(m, t0, d, g=0.25):
    n = int(d * SR); x = rng.standard_normal(n) * (0.5 + 0.5 * (rng.random(n) > 0.97)); m.add(x * env_fade(n, 0.05, 0.1), t0, g)
def creak(m, t0, g=0.5):
    n = int(0.9 * SR); t = np.arange(n) / SR
    m.add(np.sign(np.sin(2 * np.pi * (90 + 40 * np.sin(t * 7)) * t)) * 0.4 * np.exp(-t * 2) * (rng.random(n) > 0.4), t0, g)
def flare_shot(m, t0, g=0.9):
    hit(m, t0, g * 0.8, 0.8, 70); n = int(1.6 * SR); t = np.arange(n) / SR
    m.add(tile(tex("hiss", 4000), n) * np.exp(-t * 1.2), t0 + 0.05, g * 0.6)
def horn(m, t0, g=0.25, d=1.5):
    n = int(d * SR); t = np.arange(n) / SR
    m.add((np.sin(2 * np.pi * 110 * t) + 0.6 * np.sin(2 * np.pi * 165 * t)) * np.minimum(1, t / 0.1) * env_fade(n, 0, 0.4), t0, g)
def pop(m, t0, g=0.3): m.add(tone(784, 0.2, r=0.06), t0, g)
def endpad(m, t0, g=0.1):
    for f in (220, 277, 330): m.add(tone(f, 2.4, r=1.2, a=0.2, h=0.2), t0, g)

def melody(m, t0, t1, g=0.12, notes=(392, 494, 587, 494, 440, 523, 659, 523), step=0.32):
    i = 0; tt = t0
    while tt < t1: m.add(tone(notes[i % len(notes)], 0.45, r=0.16, h=0.5), tt, g); tt += step; i += 1
def beat(m, t0, t1, g=0.5, bpm=110):
    b = 60 / bpm; tt = t0; k = 0
    kk = tone(55, 0.3, r=0.1, h=0)
    while tt < t1:
        if k % 2 == 0: m.add(kk, tt, g)
        m.add(tile(tex("hat", 6000), int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80), tt + b / 2, g * 0.6)
        tt += b; k += 1

def finish(ep, sfx_path, video_path, out_path):
    vo = sfx_path.replace(".wav", "_vo.wav"); mix = sfx_path.replace(".wav", "_mix.wav")
    ep.voice_track(vo)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sfx_path, "-i", vo, "-filter_complex",
                    "[0:a]volume=0.45[m];[1:a]highpass=f=80,acompressor=threshold=-18dB:ratio=3,volume=1.8,asplit=2[v1][v2];"
                    "[m][v1]sidechaincompress=threshold=0.05:ratio=4:release=250[md];[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1:LRA=11[o]",
                    "-map", "[o]", "-ar", "44100", mix], check=True)
    tmp = out_path + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video_path, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out_path)

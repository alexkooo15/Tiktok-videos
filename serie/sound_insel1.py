import numpy as np, wave
SR = 44100; DUR = 26.0
N = int(SR * DUR); out = np.zeros(N)
rng = np.random.default_rng(3)

def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * gain

def lp(x, f):
    a = 1 - np.exp(-2 * np.pi * f / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y

def tone(f, d, r=0.25, a=0.005, harm=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + harm * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / a) * np.exp(-t / r)

def noise(d): return rng.standard_normal(int(d * SR))
def fadeenv(n, fi, fo):
    e = np.ones(n); a = int(fi * SR); b = int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if b: e[-b:] = np.linspace(1, 0, b)
    return e

# --- storm 0-4.2
st = lp(noise(4.2), 900); add(st * fadeenv(len(st), 0.2, 0.1), 0, 0.5)
rum = lp(noise(4.2), 80); add(rum * 3, 0, 0.6)
for tt in (0.9, 2.5):
    th = lp(noise(2.0), 200) * np.exp(-np.arange(int(2 * SR)) / SR * 2.5); add(th * 4, tt, 0.9)
cr = lp(noise(1.4), 2500) * np.sin(np.pi * np.arange(int(1.4 * SR)) / int(1.4 * SR)); add(cr, 3.0, 1.0)

# --- beach 4.2-11.2: waves + calm pluck melody
wv = lp(noise(7.0), 600); t = np.arange(len(wv)) / SR
add(wv * (0.5 + 0.5 * np.sin(2 * np.pi * t / 3.5)) * fadeenv(len(wv), 0.4, 0.3), 4.2, 0.35)
mel = [392, 494, 587, 494, 440, 523, 659, 523]
for i, f in enumerate(mel * 2):
    tt = 4.8 + i * 0.38
    if tt < 11.0: add(tone(f, 0.5, r=0.18, harm=0.5), tt, 0.13)
for k in range(3): add(tone(880, 0.12, r=0.05), 7.7 + k * 0.25, 0.25)   # low battery beeps
n = int(0.6 * SR); tt = np.arange(n) / SR                                 # power down
add(np.sin(2 * np.pi * np.cumsum(700 - 600 * tt / 0.6) / SR) * np.exp(-tt * 3), 9.2, 0.3)

# --- sunset 11.2-17.2: rubbing sticks + sad notes
for k in range(22):
    s = lp(noise(0.08), 3000) * np.hanning(int(0.08 * SR)); add(s, 12.2 + k * 0.11, 0.5)
for i, f in enumerate([392, 370, 349, 311]):
    add(tone(f, 0.6 if i < 3 else 1.2, r=0.3 if i < 3 else 0.7, a=0.03, harm=0.6), 14.9 + i * 0.35, 0.22)

# --- night 17.2-23.2: drone, crickets, heartbeat, shimmer, sting
n = int(6.0 * SR); tt = np.arange(n) / SR
drone = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.5 * tt)) * np.minimum(1, tt / 1.5) * (0.6 + 0.4 * tt / 6)
add(drone, 17.2, 0.25)
for k in range(30):
    add(tone(4200, 0.04, r=0.01, harm=0), 17.4 + k * 0.17 + (k % 3) * 0.03, 0.05)
for k in range(8):
    for d in (0, 0.18):
        add(lp(noise(0.15), 120) * 6 * np.exp(-np.arange(int(0.15 * SR)) / SR * 25), 19.2 + k * 0.5 + d, 0.6)
for j, f in enumerate([1319, 1568, 1976, 2349]):
    add(tone(f, 1.5, r=0.6, a=0.05, harm=0), 19.0 + j * 0.15, 0.08)
add(tone(220, 1.2, r=0.5, harm=1.0) + tone(233, 1.2, r=0.5, harm=1.0), 19.9, 0.35)
n = int(3.0 * SR); tt = np.arange(n) / SR
add(lp(noise(3.0), 1500) * (tt / 3) ** 2, 20.2, 0.5)                    # riser into freeze

# --- freeze 23.2: boom + soft pad
add(lp(noise(2.5), 60) * 8 * np.exp(-np.arange(int(2.5 * SR)) / SR * 1.5), 23.2, 0.9)
for f in (220, 277, 330):
    add(tone(f, 2.8, r=1.5, a=0.3, harm=0.2), 23.3, 0.12)


# ===== tension layer =====
def whoosh(d=0.35):
    n = int(d * SR); x = rng.standard_normal(n); y = np.zeros(n); a = 0.0
    fs = np.linspace(400, 4000, n)
    for i in range(n):
        k = min(0.99, 2 * np.pi * fs[i] / SR); a += k * (x[i] - a); y[i] = a
    return y * np.sin(np.pi * np.arange(n) / n) ** 2

def hit(d=1.2, f=45):
    n = int(d * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(f + 120 * np.exp(-t * 18)) / SR) * np.exp(-t * 3)
    return body * 1.2 + lp(rng.standard_normal(n), 300) * 3 * np.exp(-t * 6)

for tt in (0.1, 4.8, 7.6, 9.2, 11.4, 14.8, 17.4, 19.9, 20.2, 23.3):
    add(whoosh(), tt - 0.15, 0.9)
for tt, g in ((0.0, 0.8), (3.9, 1.0), (9.2, 0.6), (14.8, 0.5), (19.4, 1.0), (20.2, 1.0), (23.2, 1.2)):
    add(hit(), tt, g)
# phone vibrate buzz
n = int(0.5 * SR); t = np.arange(n) / SR
for k in range(2): add(np.sign(np.sin(2 * np.pi * 150 * t)) * 0.4 * (np.sin(np.pi * t / 0.5)), 7.6 + k * 0.6, 0.4)
# wind howl at sunset/night
n = int(12 * SR); t = np.arange(n) / SR
wind = lp(rng.standard_normal(n), 500) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 4)) * np.minimum(1, t / 2)
add(wind * 2, 14.0, 0.35)
# accelerating clock ticks at night
tt = 17.4; gap = 0.5
while tt < 23.1:
    add(tone(2000, 0.03, r=0.008, harm=0) + lp(rng.standard_normal(int(0.03 * SR)), 3000) * 0.5, tt, 0.5)
    tt += gap; gap = max(0.12, gap * 0.92)
# deep tension pulse throughout (stronger at night)
n = int(DUR * SR); t = np.arange(n) / SR
pulse = np.sin(2 * np.pi * 41 * t) * (np.sin(2 * np.pi * 1.0 * t) > 0.6)
ramp = np.where(t < 4.2, 0.5, np.where(t < 11.2, 0.15, np.where(t < 17.2, 0.35, 0.8)))
out += lp(pulse * ramp, 200) * 2.0

out = out / np.max(np.abs(out)) * 0.9
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
with wave.open("out/insel1.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

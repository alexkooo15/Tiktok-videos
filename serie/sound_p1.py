import numpy as np, wave
SR = 44100; DUR = 22.0
N = int(SR * DUR); out = np.zeros(N)
rng = np.random.default_rng(5)

def add(sig, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * g

def lp(x, f):
    a = 1 - np.exp(-2 * np.pi * f / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y

def tone(f, d, r=0.2, a=0.004, h=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + h * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / a) * np.exp(-t / r)

def kick():
    n = int(0.3 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-t * 30)) / SR) * np.exp(-t * 9)
def snare():
    n = int(0.18 * SR); t = np.arange(n) / SR
    return rng.standard_normal(n) * np.exp(-t * 22) * 0.5 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.4
def hat():
    n = int(0.05 * SR); x = np.diff(np.r_[0, rng.standard_normal(n)]); return x * np.exp(-np.arange(n) / SR * 80) * 0.35
def whoosh(d=0.3):
    n = int(d * SR); x = rng.standard_normal(n); return lp(x, 2500) * np.sin(np.pi * np.arange(n) / n) ** 2
def hit():
    n = int(0.9 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(45 + 120 * np.exp(-t * 18)) / SR) * np.exp(-t * 4) * 1.2 + lp(rng.standard_normal(n), 400) * 2 * np.exp(-t * 8)
def boing(t0):
    n = int(0.35 * SR); t = np.arange(n) / SR
    add(np.sin(2 * np.pi * np.cumsum(220 + 600 * t / 0.35) / SR) * np.exp(-t * 6), t0, 0.35)

# beat 120 bpm, half-time feel during panic, full after reveal
bpm = 120; b = 60 / bpm; t = 0.0; k = 0
while t < 18.0:
    if k % 4 in (0, 2) or (t > 6.4 and k % 2 == 0): add(kick(), t, 0.6)
    if k % 4 in (1, 3): add(snare(), t, 0.5)
    add(hat(), t + b / 2, 0.45); t += b; k += 1
# bass line
notes = [55, 55, 65.4, 49]
t = 0.0; i = 0
while t < 18.0:
    n = int(b * 2 * SR); tt = np.arange(n) / SR
    add(np.sin(2 * np.pi * notes[i % 4] * tt) * np.exp(-tt * 1.5), t, 0.45); t += b * 2; i += 1

add(hit(), 0.3, 1.0)                                  # panic hit
for k in range(4): add(tone(1000, 0.1, r=0.04), 0.5 + k * 0.5, 0.25)   # low battery beeps
add(whoosh(), 0.05, 0.8); add(whoosh(), 4.2, 0.8)
n = int(0.6 * SR)                                     # footsteps of friend
for k in range(4): add(lp(rng.standard_normal(int(0.06 * SR)), 300) * 3, 4.0 + k * 0.2, 0.5)
add(hit(), 6.0, 0.9); add(whoosh(0.5), 5.8, 1.0)       # reveal
for j, f in enumerate([1047, 1319, 1568, 2093]): add(tone(f, 0.6, r=0.25), 6.4 + j * 0.07, 0.15)   # shine
add(tone(600, 0.15, r=0.05), 8.9, 0.4)                 # plug click
# charging blips rising
for k in range(35):
    tt = 9.0 + 7.0 * (1 - (1 - k / 35) ** (1 / 3))
    add(tone(400 + k * 30, 0.06, r=0.02, h=0), tt, 0.18)
for tt in (9.6, 11.4, 13.2): add(whoosh(), tt - 0.1, 0.8); add(tone(1568, 0.25, r=0.1), tt + 0.15, 0.2)
for j, f in enumerate([523, 659, 784, 1047]): add(tone(f, 0.8, r=0.35), 16.0 + j * 0.09, 0.25)   # success
boing(16.0); boing(17.0)
add(hit(), 18.0, 0.8); add(whoosh(), 18.0, 0.8)
for f in (262, 330, 392): add(tone(f, 3.5, r=1.6, a=0.2, h=0.2), 18.2, 0.12)
add(tone(784, 0.2, r=0.06), 18.6, 0.3)

out = out / np.max(np.abs(out)) * 0.9
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
with wave.open("out/p1.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

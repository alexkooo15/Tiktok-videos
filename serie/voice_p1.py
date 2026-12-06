import subprocess, json, wave, numpy as np
LINES = [
 (0.15, "Handy leer. Zug weg. Kein Kabel."),
 (4.0, "Bis sein Kumpel das hier rausholt."),
 (6.1, "Die Slim-Powerbank."),
 (9.0, "So dünn wie dein Handy."),
 (12.5, "Und sie passt in jede Tasche."),
 (16.0, "Hundert Prozent. Zug erwischt."),
 (18.2, "Welches Gadget soll Strichi als Nächstes testen? Folg mir für Teil zwei!"),
]
SR = 22050; DUR = 22.0
out = np.zeros(int(SR * DUR)); timing = []
for i, (t0, txt) in enumerate(LINES):
    f = f"/tmp/voice/l{i}.wav"
    subprocess.run(["python3", "-m", "piper", "-m", "/tmp/voice/de-thorsten-low.onnx", "--length-scale", "0.88",
                    "--sentence-silence", "0.12", "-f", f], input=txt.encode(), check=True, capture_output=True)
    with wave.open(f) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    nz = np.nonzero(np.abs(x) > 0.01)[0]; x = x[max(0, nz[0] - 200): nz[-1] + 2000]
    d = len(x) / SR; timing.append({"t0": t0, "dur": d, "text": txt})
    i0 = int(t0 * SR); out[i0:i0 + len(x)] += x[:len(out) - i0]
    print(f"{t0:5.2f} {d:4.2f}s {txt}")
json.dump(timing, open("out/voice_p1.json", "w"))
out = out / np.max(np.abs(out)) * 0.95
with wave.open("out/voice_p1.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

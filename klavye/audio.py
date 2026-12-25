"""Muzik (ElevenLabs) + kodla uretilen efektler: somine citirtisi, tus sesleri, manyetik kalkis ve kenetlenme.
klavye/build/muzik.mp3 -> klavye/build/ses.wav (20 sn, 48 kHz stereo)"""
import numpy as np, subprocess, os, wave
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build"); SR = 48000; N = SR * 20; rng = np.random.default_rng(7)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.085", "-i", os.path.join(B, "muzik.mp3"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
mus = np.frombuffer(raw, "f4").reshape(-1, 2).astype(float); mus = np.vstack([mus, np.zeros((max(0, N - len(mus)), 2))])[:N]
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(F, len(x))
def smooth_noise(rate): k = np.arange(0, 21 * rate); return np.interp(np.arange(N) / SR * rate, k, rng.random(len(k)))
fx = np.zeros((N, 2))
def put(t, s, g=1., pan=0.):
    i = int(t * SR); s = s[:max(0, N - i)]; fx[i:i + len(s), 0] += s * g * np.sqrt((1 - pan) / 2); fx[i:i + len(s), 1] += s * g * np.sqrt((1 + pan) / 2)
T = lambda d: np.arange(int(d * SR)) / SR
# somine: derin ugultu + rastgele citirtilar
for ch in range(2): fx[:, ch] += band(rng.normal(size=N), 50, 380) * (.5 + .9 * smooth_noise(5)) * .055 + band(rng.normal(size=N), 900, 5000) * smooth_noise(9) ** 3 * .010
t = 0
while t < 19.6:
    t += rng.exponential(.085); d = rng.uniform(.002, .012); x = T(d * 6); c = band(rng.normal(size=max(len(x), 512)), rng.uniform(700, 2500), rng.uniform(4000, 11000))[:len(x)] * np.exp(-x / d); put(t, c, .30 * rng.random() ** 4 + .015, rng.uniform(-.6, .6))
# tuslar: M A N Y E T I K, sekizlik notalarda
for i in range(8):
    t0 = 7.5 + (4 - 3.75 + i * 7.5) / 24 - .012; x = T(.16)
    dn = band(rng.normal(size=len(x)), 1200, 6500) * np.exp(-x / .0035) * .5 + np.sin(2 * np.pi * (185 + 12 * (i % 3)) * x) * np.exp(-x / .020) * .55 + np.sin(2 * np.pi * 640 * x) * np.exp(-x / .009) * .22
    put(t0, dn, .42, -.35 + .1 * i); up = band(rng.normal(size=len(x)), 1800, 7500) * np.exp(-x / .0025); put(t0 + .115, up, .10, -.35 + .1 * i)
# manyetik kalkis: yukselen ugultu
x = T(3.2); f = 52 + 60 * np.clip((x - .9) / 1.8, 0, 1) ** 1.4; ph = 2 * np.pi * np.cumsum(f) / SR; env = np.clip(x / 1.0, 0, 1) ** 2 * np.clip((3.2 - x) / 1.2, 0, 1)
put(4.0, (np.sin(ph) + .45 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * env * (1 + .2 * np.sin(2 * np.pi * 8 * x)), .10)
# katmanlarin acilmasi: hava + tiz pirilti
x = T(1.3); put(10.0, band(rng.normal(size=len(x)), 300, 3500) * np.clip(x / .05, 0, 1) * np.exp(-x / .30), .17)
for k in range(10): x = T(.5); put(10.02 + k * .035, np.sin(2 * np.pi * rng.uniform(2200, 5200) * x) * np.exp(-x / .07), .012, rng.uniform(-.7, .7))
# kenetlenme oncesi emis + 15. saniyede vurus
x = T(.85); put(14.15, band(rng.normal(size=len(x)), 250, 5000) * (x / .85) ** 4, .22)
for k in range(12): x = T(.05); put(14.78 + .21 * (k / 12) ** .8, band(rng.normal(size=len(x)), 1500, 8000) * np.exp(-x / .003), .07 + .01 * k, rng.uniform(-.6, .6))
x = T(1.2); put(15.0, np.sin(2 * np.pi * (46 * x + 34 * .05 * (1 - np.exp(-x / .05)))) * np.exp(-x / .28), .42); put(15.0, band(rng.normal(size=len(x)), 900, 7000) * np.exp(-x / .007), .38); put(15.0, sum(np.sin(2 * np.pi * q * x) * np.exp(-x / d) for q, d in ((1240, .10), (2310, .06), (3170, .04))), .05)
mix = mus * 1.0 + fx * .75; tt = np.arange(N) / SR
mix *= np.clip(tt / .05, 0, 1)[:, None] * np.clip((20 - tt) / .7, 0, 1)[:, None]
w = wave.open(os.path.join(B, "ham.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix / max(1, np.abs(mix).max() / .98), -1, 1) * 32767).astype("<i2").tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(B, "ham.wav"), "-af", "loudnorm=I=-15:TP=-1.2:LRA=11", "-ar", str(SR), os.path.join(B, "ses.wav")], check=True)
print(subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(B, "ses.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr[-420:])

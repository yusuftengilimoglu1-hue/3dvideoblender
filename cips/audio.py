"""Muzik + efektler (tamamen numpy ile sentez). -> build/audio.wav"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; FR = [96, 150, 150, 135, 150, 210, 150, 180, 222]; CUT = np.cumsum([0] + FR) / 30; DUR = CUT[-1]
rng = np.random.default_rng(0); N = int(DUR * SR) + SR
mus, fx = np.zeros((N, 2)), np.zeros((N, 2))
def T(d): return np.arange(int(d * SR)) / SR
def flt(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], 'band', fs=SR, output='sos')
    elif lo: s = butter(o, lo, 'high', fs=SR, output='sos')
    else: s = butter(o, hi, 'low', fs=SR, output='sos')
    return sosfilt(s, x)
def ns(d): return rng.normal(0, 1, int(d * SR))
def add(b, t, x, g=1, pan=0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    x = x[:N - i]; b[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414; b[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414
def env(n, a, r):
    e = np.ones(n); A, R = int(a * SR), int(r * SR); e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R); return e
# --- muzik 112 bpm
B = 60 / 112
def kick():
    t = T(.32); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 32)))) * np.exp(-t * 11)
def clap():
    t = T(.2); return flt(ns(.2), 900, 6000) * (np.exp(-t * 28) + .6 * np.exp(-((t - .012) / .004) ** 2)) * .5
def hat(d=.05): t = T(d); return flt(ns(d), 8000) * np.exp(-t * 70) * .35
def pluck(f, d=.5):
    t = T(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 25) + .15 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 7) * env(len(t), .003, .05)
def bass(f, d): t = T(d); return np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t))) * env(len(t), .008, .05)
m = lambda n: 440 * 2 ** ((n - 69) / 12)
CH = [(45, [69, 72, 76, 79]), (41, [69, 72, 77, 81]), (48, [67, 72, 76, 79]), (43, [67, 71, 74, 79])]
pat = [0, 2, 1, 3, 2, 1, 3, 2]
beat = 0; drop = CUT[1]; stop = CUT[8] + 14 / 30; back = CUT[8] + 41 / 30
while beat * B < DUR - .2:
    t = beat * B; b, notes = CH[int(beat // 4) % 4]; quiet = stop <= t < back; full = t >= drop - .05 and not quiet
    for h in range(2):
        tt = t + h * B / 2; k = int((beat * 2 + h)) % 8
        if not quiet: add(mus, tt, pluck(m(notes[pat[k]])), .16, .35 * (-1) ** k)
        if full: add(mus, tt, hat(), .30 if h else .16, .2); add(mus, tt + B / 4, hat(.03), .10, -.2)
    if full:
        add(mus, t, kick(), .55)
        if beat % 2: add(mus, t, clap(), .34)
        add(mus, t + B / 2, bass(m(b - 12 + 12), B * .42), .20)
        if beat % 4 in (0, 3): add(mus, t, bass(m(b), B * .3), .16)
    if beat % 4 == 0 and not quiet:
        for n in notes[:3]:
            tt = T(B * 4); add(mus, t, np.sin(2 * np.pi * m(n - 12) * tt + .3 * np.sin(2 * np.pi * 5 * tt)) * env(len(tt), .2, .4), .035, (n % 3 - 1) * .4)
    beat += 1
# --- efekt yapi taslari
def whoosh(d=.45, lo=300, hi=5000):
    x = ns(d); t = np.linspace(0, 1, len(x)); a, b = flt(x, 200, 1200), flt(x, 1200, 7000); return (a * (1 - t) + b * t) * np.sin(np.pi * t ** 1.4) ** 2 * .5
def thud(f=70, d=.25): t = T(d); return np.sin(2 * np.pi * f * t * (1 + .6 * np.exp(-t * 40))) * np.exp(-t * 20) + flt(ns(d), None, 500) * np.exp(-t * 45) * .8
def tick(d=.05, lo=2500, hi=9000): t = T(d); return flt(ns(d), lo, hi) * np.exp(-t * 110)
def crunch(d=.35, n=34):
    o = np.zeros(int(d * SR) + 4000)
    for _ in range(n):
        i = int(rng.beta(1.2, 2.6) * d * SR); g = rng.uniform(.2, 1); x = flt(ns(.03), rng.uniform(900, 2500), rng.uniform(5000, 12000)) * np.exp(-T(.03) * rng.uniform(120, 300)); o[i:i + len(x)] += g * x
    return o
def pop(): t = T(.3); return np.sin(2 * np.pi * (170 * t + 5 * (1 - np.exp(-t * 60)))) * np.exp(-t * 26) + flt(ns(.3), 700, 9000) * np.exp(-t * 32) * .8
def hiss(d): return flt(ns(d), 3500, 11000) * env(int(d * SR), .02, d * .6) * .35
def bed(k, x, g, fi=.12, fo=.15):
    x = x * env(len(x), fi, fo); add(fx, CUT[k], x, g, -.35); add(fx, CUT[k] + .011, x, g, .35)
L = [f / 30 for f in FR]
for k in range(1, 9): add(fx, CUT[k] - .24, whoosh(), .55, .3 * (-1) ** k)
# 1 kanca
add(fx, .02, whoosh(.35), .35); add(fx, .25, flt(ns(.55), 1200, 6000) * env(int(.55 * SR), .1, .2) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 19 * T(.55)))), .13)
for i in range(16): add(fx, .80 + i * .028, tick(), .5, (i - 8) / 12)
add(fx, 1.35, flt(ns(.55), 2500, 9000) * env(int(.55 * SR), .2, .2), .10); add(fx, 1.80, pop(), .5); add(fx, 1.82, crunch(.5, 50), .6)
# 2 hasat
for _ in range(46): add(fx, CUT[1] + rng.uniform(0, L[1] - .2), thud(rng.uniform(55, 120), .2), rng.uniform(.08, .30), rng.uniform(-.6, .6))
bed(1, flt(ns(L[1]), None, 160), .30)
# 3 su
x = flt(ns(L[2]), 700, 7500); bed(2, x * (1 + .25 * flt(ns(L[2]), None, 6) * 40).clip(.4, 1.6), .11)
for _ in range(90): f = rng.uniform(500, 1500); t = T(.07); add(fx, CUT[2] + rng.uniform(0, L[2] - .1), np.sin(2 * np.pi * (f * t + f * 4 * t * t)) * np.exp(-t * 50), rng.uniform(.02, .07), rng.uniform(-.8, .8))
# 4 soyma
t = T(L[3]); bed(3, flt(ns(L[3]), 900, 5000) * (.55 + .45 * np.sin(2 * np.pi * 9 * t)) + .5 * flt(ns(L[3]), 60, 220), .13)
# 5 dilim
t = T(L[4]); bed(4, np.sin(2 * np.pi * 98 * t) * .4 + .3 * np.sin(2 * np.pi * 196 * t + np.sin(2 * np.pi * 5 * t)) + flt(ns(L[4]), 3000, 8000) * .25 * (.5 + .5 * np.sin(2 * np.pi * 2.6 * 6 * t)), .09)
for i in range(int(L[4] * 13.2)): add(fx, CUT[4] + i / 13.2, tick(.05, 1800, 8000), .30 * rng.uniform(.7, 1.1), rng.uniform(-.2, .2))
# 6 kizartma
x = flt(ns(L[5]), 2200, 12000) * .55 + flt(ns(L[5]), 300, 1200) * .3; bed(5, x, .15, .05, .2)
for _ in range(420): add(fx, CUT[5] + rng.uniform(0, L[5] - .05), tick(.025, rng.uniform(1500, 4000), 11000), rng.uniform(.04, .28), rng.uniform(-.8, .8))
# 7 tambur
for _ in range(120): add(fx, CUT[6] + rng.uniform(0, L[6] - .1), crunch(.05, 4), rng.uniform(.05, .22), rng.uniform(-.7, .7))
t = T(L[6]); bed(6, flt(ns(L[6]), 5000, 13000) * (.6 + .4 * np.sin(2 * np.pi * 3 * t)) + .8 * flt(ns(L[6]), 50, 150), .08)
# 8 paket
for _ in range(60): add(fx, CUT[7] + rng.uniform(.75, 2.75), crunch(.05, 4), rng.uniform(.08, .28), rng.uniform(-.3, .3))
for a in (.05, 2.95): add(fx, CUT[7] + a, flt(ns(.7), 80, 700) * env(int(.7 * SR), .15, .3), .16)
for a in (1.4, 4.45): add(fx, CUT[7] + a, thud(90, .2), .30, .3 if a < 2 else 0); 
add(fx, CUT[7] + 4.5, hiss(.7), .7); add(fx, CUT[7] + 5.1, crunch(.25, 16) * .5, .35)
# 9 final
t0 = CUT[8]; add(fx, t0 + 14 / 30, thud(58, .4), 1.0); add(fx, t0 + 14 / 30, crunch(.3, 26), .4); add(fx, t0 + 1.0, crunch(.4, 22), .22)
add(fx, t0 + 41 / 30, pop(), 1.1); add(fx, t0 + 41 / 30 + .02, crunch(.8, 90), .8); add(fx, t0 + 41 / 30, whoosh(.8), .5)
for _ in range(46): add(fx, t0 + rng.uniform(2.7, 5.4), crunch(.06, 5), rng.uniform(.05, .22), rng.uniform(-.8, .8))
ir = ns(.5) * np.exp(-T(.5) * 9); ir /= np.sqrt((ir ** 2).sum())
wet = np.stack([fftconvolve(fx[:, c], np.roll(ir, c * 37))[:N] for c in (0, 1)], 1)
duck = np.ones(N); i = int(back * SR); duck[i:i + SR // 2] = np.linspace(.35, 1, SR // 2)
mix = mus * duck[:, None] * .62 + fx * 1.0 + wet * .10
mix = mix[:int(DUR * SR)]; fo = int(.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.tanh(mix / np.percentile(np.abs(mix), 99.7) * .8) * .89
wavfile.write('build/audio.wav', SR, (mix * 32767).astype(np.int16)); print('ses', round(len(mix) / SR, 2), 's rms', round(float(20 * np.log10(np.sqrt((mix ** 2).mean()))), 1))

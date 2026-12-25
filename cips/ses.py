"""python ses.py : ElevenLabs anlatimini cumlelere boler, sahnelere yerlestirir, muzigi altinda kisar -> build/audio_son.wav"""
import subprocess, numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 48000; FR = [96, 150, 150, 135, 150, 210, 150, 180, 222]; CUT = np.cumsum([0] + FR) / 30
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'build/ses/anlatim.mp3', '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=75,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,equalizer=f=3500:t=q:w=1:g=2', 'build/ses/tek.wav'], check=True)
v = wavfile.read('build/ses/tek.wav')[1].astype(np.float32) / 32768
# cumleler arasindaki bosluklar (kaynakta sn) ve ilk hecenin videodaki yeri
GAP = [(1.88, 2.72), (7.52, 8.20), (12.18, 12.88), (14.83, 15.52), (20.10, 20.86), (27.12, 27.76), (30.31, 30.88), (34.88, 35.57), (37.44, 38.29)]
YER = [.40, CUT[1] + .12, CUT[2] + .50, CUT[3] + .65, CUT[4] + .20, CUT[5] + .30, CUT[6] + .70, CUT[7] + .95, CUT[8] + .60, CUT[8] + 4.05]
E = np.sqrt(uniform_filter1d(v ** 2, int(.03 * SR)).clip(0)); kes = [0.] + [(int(a * SR) + int(np.argmin(E[int(a * SR):int(b * SR)]))) / SR for a, b in GAP] + [len(v) / SR]
SEG = [(a, b, t - float(np.where(E[int(a * SR):int(b * SR)] > .02)[0][0]) / SR) for a, b, t in zip(kes, kes[1:], YER)]
sr, m = wavfile.read('build/audio.wav'); m = m.astype(np.float32) / 32768; assert sr == SR
o = np.zeros(len(m), np.float32)
for i, (a, b, t) in enumerate(SEG):
    x = v[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); f = int(.05 * SR); x[-f:] *= np.linspace(1, 0, f)
    e = np.sqrt(uniform_filter1d(x ** 2, 480).clip(0)); on = np.where(e > .02)[0]; k = int(np.searchsorted(CUT, t + on[0] / SR, 'right') - 1); s = int(t * SR); son = t + on[-1] / SR
    print(f'{i + 1:2d} sahne {k + 1}: {t + on[0] / SR:5.2f}-{son:5.2f}  sahne sonu {CUT[k + 1]:5.2f}', 'TASIYOR' if son > CUT[k + 1] else '', 'kenar', round(float(e[:480].max()), 3), round(float(e[-2880:-2400].max()), 3))
    o[s:s + len(x)] += x[:len(o) - s]; wavfile.write(f'build/ses/c{i + 1:02d}.wav', SR, (x * 32767).clip(-32767, 32767).astype(np.int16))
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
act = np.sqrt(uniform_filter1d(o ** 2, int(.05 * SR)).clip(0)) > .015
g = maximum_filter1d(act.astype(np.float32), int(.45 * SR)); g = uniform_filter1d(g, int(.22 * SR)); duck = 10 ** (-10.5 * g / 20)
o *= 10 ** ((-17 - db(o[act])) / 20); y = o[:, None] + m * duck[:, None]
print('konusma', round(db(o[act]), 1), 'altindaki muzik', round(db((m * duck[:, None])[act]), 1), 'konusmasiz', round(db(m[~act]), 1), 'tepe', round(float(np.abs(y).max()), 2))
y = np.where(np.abs(y) > .8, np.sign(y) * (.8 + .18 * np.tanh((np.abs(y) - .8) / .18)), y)
wavfile.write('build/audio_son.wav', SR, (y * 32767).astype(np.int16)); print('sure', len(y) / SR)

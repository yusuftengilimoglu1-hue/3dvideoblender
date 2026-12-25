"""python ses.py : ElevenLabs anlatimini cumlelere boler, sahnelere yerlestirir, muzigi altinda kisar -> build/audio_son.wav"""
import subprocess, numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 48000; FR = [96, 150, 150, 135, 150, 210, 150, 180, 222]; CUT = np.cumsum([0] + FR) / 30
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'build/ses/anlatim.mp3', '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=75,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,equalizer=f=3500:t=q:w=1:g=2', 'build/ses/tek.wav'], check=True)
v = wavfile.read('build/ses/tek.wav')[1].astype(np.float32) / 32768
# (kaynakta bas, son, videoda baslangic)
SEG = [(.00, 1.95, .35), (3.00, 7.95, CUT[1] + .15), (8.60, 12.75, CUT[2] + .45), (13.18, 15.45, CUT[3] + .6), (15.80, 20.45, CUT[4] + .2), (20.72, 27.05, CUT[5] + .25), (27.34, 30.44, CUT[6] + .7), (30.50, 34.65, CUT[7] + .9), (34.80, 37.15, CUT[8] + .38), (37.36, 39.76, CUT[8] + 4.0)]
sr, m = wavfile.read('build/audio.wav'); m = m.astype(np.float32) / 32768; assert sr == SR
o = np.zeros(len(m), np.float32)
for i, (a, b, t) in enumerate(SEG):
    x = v[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); f = int(.05 * SR); x[-f:] *= np.linspace(1, 0, f)
    e = np.sqrt(uniform_filter1d(x ** 2, 480)); on = np.where(e > .02)[0]; k = int(np.searchsorted(CUT, t, 'right') - 1); s = int(t * SR); son = t + on[-1] / SR
    print(f'{i + 1:2d} sahne {k + 1}: {t + on[0] / SR:5.2f}-{son:5.2f}  sahne sonu {CUT[k + 1]:5.2f}', 'TASIYOR' if son > CUT[k + 1] else '', 'kenar', round(float(e[:480].max()), 3), round(float(e[-2880:-2400].max()), 3))
    o[s:s + len(x)] += x[:len(o) - s]; wavfile.write(f'build/ses/c{i + 1:02d}.wav', SR, (x * 32767).clip(-32767, 32767).astype(np.int16))
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
act = np.sqrt(uniform_filter1d(o ** 2, int(.05 * SR))) > .015
g = maximum_filter1d(act.astype(np.float32), int(.45 * SR)); g = uniform_filter1d(g, int(.22 * SR)); duck = 10 ** (-10.5 * g / 20)
o *= 10 ** ((-17 - db(o[act])) / 20); y = o[:, None] + m * duck[:, None]
print('konusma', round(db(o[act]), 1), 'altindaki muzik', round(db((m * duck[:, None])[act]), 1), 'konusmasiz', round(db(m[~act]), 1), 'tepe', round(float(np.abs(y).max()), 2))
y = np.where(np.abs(y) > .8, np.sign(y) * (.8 + .18 * np.tanh((np.abs(y) - .8) / .18)), y)
wavfile.write('build/audio_son.wav', SR, (y * 32767).astype(np.int16)); print('sure', len(y) / SR)

"""python post.py karedizini cikti.mp4 [crf]  : yazilar + gecisler + ses, kareleri ffmpeg'e akitir"""
import sys, os, math, subprocess, numpy as np
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]; CRF = sys.argv[3] if len(sys.argv) > 3 else '16'
FR = [96, 150, 150, 135, 150, 210, 150, 180, 222]; CUT = np.cumsum([0] + FR); TOT = CUT[-1]
W, H = Image.open(f'{SRC}/s1_0001.png').size; K = W / 1440
F = lambda s, b='Black': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{b}.otf', int(s * K))
YEL, WHT = (255, 205, 30), (255, 255, 255)
STEP = {1: ('HASAT', '1 kg cips için yaklaşık 4 kg patates'), 2: ('YIKAMA', 'Toprak ve çamur suyla temizlenir'), 3: ('SOYMA', 'Dönen silindirler kabuğu kazır'),
        4: ('DİLİMLEME', 'Kalınlık: yaklaşık 1,5 mm'), 5: ('KIZARTMA', '180 °C yağda yaklaşık 3 dakika'), 6: ('ÇEŞNİ', 'Tuz ve baharat sıcakken yapışır'), 7: ('PAKETLEME', 'İçindeki hava değil, azot gazı!')}


@lru_cache(None)
def text(s, size, col=WHT, weight='Black', plate=None):
    f = F(size, weight); b = f.getbbox(s); pad = int(46 * K); w, h = b[2] - b[0] + 2 * pad, int(size * K * 1.0) + 2 * pad
    im = Image.new('RGBA', (w, h)); 
    if plate:
        ImageDraw.Draw(im).rounded_rectangle([pad * .35, pad * .55, w - pad * .35, h - pad * .55], int(30 * K), fill=plate); d = ImageDraw.Draw(im)
    else:
        sh = Image.new('RGBA', (w, h)); ImageDraw.Draw(sh).text((w / 2, h / 2 + 7 * K), s, font=f, fill=(0, 0, 0, 210), anchor='mm', stroke_width=int(7 * K), stroke_fill=(0, 0, 0, 210)); im = sh.filter(ImageFilter.GaussianBlur(9 * K)); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), s, font=f, fill=col, anchor='mm', stroke_width=0 if plate else int(4 * K), stroke_fill=(25, 15, 10)); return im


@lru_cache(None)
def badge(n):
    R = int(86 * K); q = 3; im = Image.new('RGBA', (R * 2 * q, R * 2 * q)); d = ImageDraw.Draw(im); d.ellipse([6, 6, R * 2 * q - 6, R * 2 * q - 6], fill=YEL, outline=(25, 15, 10), width=int(7 * K * q)); im = im.resize((R * 2, R * 2), Image.LANCZOS)
    ImageDraw.Draw(im).text((R, R), str(n), font=F(112), fill=(30, 18, 8), anchor='mm'); return im


def back(t): t = min(max(t, 0), 1); c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def put(im, el, cx, cy, s=1.0, a=1.0, rot=0):
    if s <= .02 or a <= 0: return
    if abs(s - 1) > .002: el = el.resize((max(1, int(el.width * s)), max(1, int(el.height * s))), Image.BICUBIC)
    if rot: el = el.rotate(rot, Image.BICUBIC, expand=True)
    if a < 1: el = el.copy(); el.putalpha(el.getchannel('A').point(lambda v: int(v * a)))
    im.paste(el, (int(cx - el.width / 2), int(cy - el.height / 2)), el)


def overlay(im, k, f):
    n = FR[k]; o = 1 - max(0, (f - (n - 6)) / 6)
    X, Y = W / 2, 385 * K
    if k == 0:
        put(im, text('BU PATATES', 150), X, Y, back((f - 3) / 9))
        if f > 34: put(im, text('NASIL CİPS OLUR?', 142, YEL), X, Y + 175 * K, back((f - 34) / 9))
    elif k in STEP:
        t, s = STEP[k]; put(im, badge(k), X, Y - 40 * K, back((f - 3) / 9)); put(im, text(t, 168), X, Y + 135 * K, back((f - 6) / 9)); put(im, text(s, 60, (30, 18, 8), 'Bold', YEL), X, Y + 285 * K, back((f - 13) / 9))
    else:
        if 44 <= f < 118: put(im, text('ÇITIR ÇITIR!', 184, YEL), X, Y, back((f - 44) / 8) * (1 - max(0, (f - 112) / 6)), 1, 4 * math.sin(f * .5) * math.exp(-(f - 44) / 12))
        if f >= 122: put(im, text('SENİN FAVORİ AROMAN NE?', 90), X, Y, back((f - 122) / 9))
        if f >= 134: put(im, text('Yorumlara yaz!', 78, (30, 18, 8), 'ExtraBold', YEL), X, Y + 150 * K, back((f - 134) / 9) * (1 + .025 * math.sin(f * .28)))
    # ilerleme cubugu
    d = ImageDraw.Draw(im, 'RGBA'); p = (CUT[k] + f) / TOT; y = 205 * K; x0, x1 = 170 * K, W - 170 * K; h = 7 * K
    d.rounded_rectangle([x0, y - h, x1, y + h], h, fill=(0, 0, 0, 90)); d.rounded_rectangle([x0, y - h, x0 + max(2 * h, (x1 - x0) * p), y + h], h, fill=(*YEL, 255))


def warp(im, k, f):
    """Kesmelerde kisa yakinlasma + bulanikliK."""
    n = FR[k]; z = 0
    if k < 8 and f >= n - 5: z = ((f - (n - 6)) / 6) ** 2 * .22
    elif k > 0 and f < 6: z = -(1 - f / 6) ** 2 * .0 + (1 - f / 6) ** 3 * .20
    if z <= .004: return im
    acc = None
    for q in np.linspace(max(0, z - .07), z, 7):
        w, h = W / (1 + q), H / (1 + q); a = np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2)), np.float32); acc = a if acc is None else acc + a
    return Image.fromarray((acc / 7).clip(0, 255).astype(np.uint8))


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r2 = ((xx / W - .5) ** 2 + ((yy / H - .5) * .9) ** 2); VIG = (1 - .42 * np.clip(r2 - .06, 0, 1))[..., None]; TOP = (1 - .28 * np.clip(1 - yy / (H * .30), 0, 1) ** 1.2)[..., None]; GR = np.random.default_rng(1).normal(0, 1.5, (H + 64, W + 64, 1)).astype(np.float32)


def steam(a, f):
    o = np.zeros((40, 24), np.float32); h, w = np.mgrid[0:40, 0:24]
    for i in range(16):
        ph = (f / 95 + i * .618) % 1; cx = 24 * ((i * .37) % 1) + 2.2 * math.sin(f * .03 + i * 2); cy = 34 - 40 * ph; o += np.exp(-(((w - cx) / (2.5 + 5 * ph)) ** 2 + ((h - cy) / (3.5 + 6 * ph)) ** 2)) * math.sin(math.pi * ph) * .17
    m = np.asarray(Image.fromarray((o.clip(0, .5) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255; return a * (1 - m) + np.array([255, 240, 220], np.float32) * m


def frame(g):
    k = int(np.searchsorted(CUT, g, 'right') - 1); f = g - CUT[k]
    im = Image.open(f'{SRC}/s{k + 1}_{f + 1:04d}.png').convert('RGB'); im = warp(im, k, f); a = np.asarray(im, np.float32)
    if k == 5: a = steam(a, f)
    a = a * VIG * TOP + GR[(g * 7) % 64:(g * 7) % 64 + H, (g * 13) % 64:(g * 13) % 64 + W]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); overlay(im, k, f); return im.tobytes()


if __name__ == '__main__':
    if OUT.endswith('.jpg'):
        fs = list(map(int, sys.argv[3].split(','))); s = Image.new('RGB', (len(fs) * 300, int(300 * H / W)))
        for i, g in enumerate(fs): s.paste(Image.frombytes('RGB', (W, H), frame(g)).resize((300, s.height), Image.LANCZOS), (i * 300, 0))
        s.save(OUT, quality=90); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', 'build/audio_son.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', CRF, '-maxrate', '28M', '-bufsize', '40M', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for i in range(0, TOT, 24):
            for b in ex.map(frame, range(i, min(TOT, i + 24))): p.stdin.write(b)
            print(i, flush=True) if i % 240 == 0 else None
    p.stdin.close(); print('kod', p.wait())

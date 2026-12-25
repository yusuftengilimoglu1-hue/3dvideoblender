"""fire_raw (yogunluk) -> fire/####.jpg (renkli, siyah zemin, toplamali) + fire_lum.json (isik titresimi icin parlaklik)"""
import numpy as np, glob, os, json, sys
from PIL import Image, ImageFilter
from concurrent.futures import ProcessPoolExecutor
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build"); K = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
X = [0, .06, .18, .38, .62, 1.0]; C = np.array([(0, 0, 0), (.10, .009, .0), (.46, .085, .004), (.92, .32, .020), (1, .62, .10), (1, .86, .34)])   # dogrusal renk
def one(p):
    a = np.asarray(Image.open(p)).astype(np.float32); a /= 65535. if a.max() > 255 else 255.
    k = np.array([.25, .5, .25]);
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, a)
    h, w = a.shape; yy = np.linspace(1, 0, h)[:, None]; xx = np.linspace(-1, 1, w)[None]
    a = a * np.clip((1 - np.abs(xx)) / .12, 0, 1) * np.clip((1 - yy) / .15, 0, 1); v = np.clip(1 - np.exp(-a * 3.2 * K), 0, 1)
    v = v * (1 - .35 * np.clip(1 - yy / .10, 0, 1)); c = np.stack([np.interp(v, X, C[:, i]) for i in range(3)], -1)
    s = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((s * 255 + .5).astype("u1")).save(os.path.join(B, "fire", os.path.basename(p)[:-4] + ".jpg"), quality=93, subsampling=0); return float(c.mean())
if __name__ == "__main__":
    os.makedirs(os.path.join(B, "fire"), exist_ok=True); P = sorted(glob.glob(os.path.join(B, "fire_raw", "*.png")))
    with ProcessPoolExecutor() as ex: lum = list(ex.map(one, P, chunksize=8))
    if len(P) == 480: json.dump(lum, open(os.path.join(B, "fire_lum.json"), "w"))
    print(len(P), "kare", min(lum), max(lum))

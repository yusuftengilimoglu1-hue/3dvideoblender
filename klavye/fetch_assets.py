"""Poly Haven (CC0) doku, model ve HDRI indirir: klavye/assets/"""
import json, pathlib, urllib.request, hashlib
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).parent / "assets"
TEX = {"wood_table_worn": "4k", "wood_planks": "2k", "weathered_brown_planks": "2k", "rough_wood": "2k",
       "bark_brown_02": "2k", "rustic_stone_wall_02": "2k", "pine_bark": "1k", "burned_ground_01": "1k",
       "poly_wool_herringbone": "1k", "stone_tiles_02": "2k"}
MODELS = {"Lantern_01": "2k", "ArmChair_01": "1k", "mid_century_lounge_chair": "1k", "book_encyclopedia_set_01": "1k",
          "decorative_book_set_01": "1k", "potted_plant_01": "1k", "potted_plant_04": "2k", "fern_02": "1k",
          "wicker_basket_01": "1k", "wooden_bookshelf_worn": "1k", "mantel_clock_01": "1k", "brass_candleholders": "1k",
          "Ukulele_01": "1k", "wooden_axe": "1k", "wooden_lantern_01": "1k", "throw_pillows_01": "1k", "treasure_chest": "1k"}
HDRIS = {"pond_bridge_night": "2k"}
H = {"User-Agent": "blender-texture-fetch"}

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=180).read()

def save(url, dst, md5=None):
    if dst.exists() and (not md5 or hashlib.md5(dst.read_bytes()).hexdigest() == md5): return
    dst.parent.mkdir(parents=True, exist_ok=True)
    data = get(url)
    if md5 and hashlib.md5(data).hexdigest() != md5: raise RuntimeError("md5 uyusmuyor: " + url)
    dst.write_bytes(data)

def files(i): return json.loads(get("https://api.polyhaven.com/files/" + i))

jobs = []
for i, r in TEX.items():
    f = files(i)
    for key, short in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough"), ("Displacement", "disp")):
        if key in f:
            e = f[key][r]["jpg"]; jobs.append((e["url"], ROOT / "tex" / i / (short + ".jpg"), e["md5"]))
for i, r in MODELS.items():
    e = files(i)["blend"][r]["blend"]
    jobs.append((e["url"], ROOT / "models" / i / (i + ".blend"), e["md5"]))
    for rel, inc in e["include"].items():
        assert ".." not in rel and not rel.startswith("/")
        jobs.append((inc["url"], ROOT / "models" / i / rel, inc["md5"]))
for i, r in HDRIS.items():
    e = files(i)["hdri"][r]["hdr"]; jobs.append((e["url"], ROOT / "hdri" / (i + ".hdr"), e["md5"]))
with ThreadPoolExecutor(12) as ex: list(ex.map(lambda j: save(*j), jobs))
print(len(jobs), "dosya hazir")

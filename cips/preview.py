"""python preview.py N [kareler: 1,40,80 | a:b:adim] [olcek%] [spp]"""
import sys, os, time, importlib
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
n = int(sys.argv[1]); fr = sys.argv[2]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 25; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 16
here = os.path.dirname(os.path.abspath(__file__)); p = f'{here}/build/shot{n}.blend'
bpy.ops.wm.open_mainfile(filepath=p)
s = bpy.context.scene
s.render.resolution_percentage = pct; s.cycles.samples = spp; s.cycles.device = 'CPU'; s.render.threads_mode = 'AUTO'
s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.adaptive_threshold = 0.1
fs = range(*map(int, fr.split(':'))) if ':' in fr else map(int, fr.split(','))
os.makedirs(f'{here}/build/prev', exist_ok=True)
s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
for f in fs:
    t = time.time(); s.frame_set(f); s.render.filepath = f'{here}/build/prev/s{n}_{f:04d}.jpg'
    bpy.ops.render.render(write_still=True); print('KARE', f, round(time.time() - t, 1), 's', flush=True)

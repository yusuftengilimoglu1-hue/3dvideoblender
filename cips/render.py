"""Colab: python render.py N olcek% spp ciktidizini [bas son]"""
import sys, os, time, bpy
n, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.open_mainfile(filepath=f'shot{n}.blend')
s = bpy.context.scene
if n == '6':  # yag: lambanin sert yansimasi yirtik kagit gibi duruyordu, dalgalar dilimlerin kenarini ortuyordu
    o = s.objects['oil']; o.location.z = -.045
    for m, q in zip([m for m in o.modifiers if m.type == 'DISPLACE'], (.55, .55, .7)): m.strength *= q
    next(x for x in o.active_material.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Roughness'].default_value = .12
    for l in s.objects:
        if l.type == 'LIGHT' and abs(l.location.x + 3) < .1 and abs(l.location.y - 4.5) < .1: l.visible_glossy = False; print('YAMA', l.name, flush=True)
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'
p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
print('AYGIT', [(d.name, d.type, d.use) for d in p.devices], flush=True)
assert any(d.use for d in p.devices)
c = s.cycles; c.device = 'GPU'; c.samples = spp; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.denoising_prefilter = 'FAST'; c.adaptive_threshold = float(os.environ.get('ESIK', 0.04)) if pct > 50 else 0.08
c.max_bounces = int(os.environ.get('SEK', 8)); c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 5
c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
s.render.resolution_percentage = pct
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_depth = '8'; s.render.image_settings.compression = 15
os.makedirs(out, exist_ok=True)
ATLA = set(open('atla.txt').read().split('\n')) if os.path.exists('atla.txt') else set()  # yerelde zaten olan kareler
st = int(os.environ.get('ADIM', 1))
a, b = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (1, s.frame_end)
for f in range(a, b + 1, st):
    fp = f'{out}/s{n}_{f:04d}.png'
    if f'{n} {f}' in ATLA: continue
    if os.path.exists(fp) and os.path.getsize(fp) > 1000: continue
    t = time.time(); s.frame_set(f); s.render.filepath = os.path.abspath(out) + '/tmp_' + n + '.png'
    bpy.ops.render.render(write_still=True); os.replace(s.render.filepath, fp); print('KARE', n, f, round(time.time() - t, 2), flush=True)
print('BITTI', n, flush=True)

"""kullanim: python preview.py olcek ornek kare[,kare...] cikti_klasoru"""
import bpy, sys, os
bpy.context.preferences.system.gpu_backend = "VULKAN"
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "sahne.blend")); S = bpy.context.scene
bpy.context.preferences.system.gl_texture_limit = "CLAMP_512"; S.eevee.shadow_pool_size = "128"; S.eevee.shadow_ray_count = 1; S.eevee.shadow_step_count = 2; S.render.use_motion_blur = False   # islemciyle onizleme icin hafiflet
S.render.resolution_percentage = int(sys.argv[1]); S.eevee.taa_render_samples = int(sys.argv[2]); os.makedirs(sys.argv[4], exist_ok=True)
print("ACILDI", flush=True)
for f in map(int, sys.argv[3].split(",")): S.frame_set(f); S.render.filepath = os.path.join(sys.argv[4], f"{f:04d}.png"); bpy.ops.render.render(write_still=True)

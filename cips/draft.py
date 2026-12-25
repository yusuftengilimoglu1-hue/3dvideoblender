import bpy, sys, os
n = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f'build/shot{n}.blend'); s = bpy.context.scene
s.render.resolution_percentage = 14; c = s.cycles; c.device = 'CPU'; c.samples = 5; c.max_bounces = 4; c.denoiser = 'OPENIMAGEDENOISE'; s.render.use_motion_blur = False
s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.image_settings.file_format = 'JPEG'; os.makedirs('build/draft', exist_ok=True)
for f in range(1, s.frame_end + 1, 6): s.frame_set(f); s.render.filepath = os.path.abspath(f'build/draft/s{n}_{f:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('BITTI', n)

"""python build.py 1 2 ...  -> build/shotN.blend"""
import sys, os, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(H)
import bpy, shots_a
try:
    import shots_b
except ImportError:
    shots_b = None
os.makedirs('build', exist_ok=True)
for n in sys.argv[1:]:
    t = time.time()
    fn = getattr(shots_a, 'shot' + n, None) or getattr(shots_b, 'shot' + n)
    fn()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=f'{H}/build/shot{n}.blend', compress=True)
    print('SHOT', n, bpy.context.scene.frame_end, 'kare', round(time.time() - t, 1), 's', os.path.getsize(f'{H}/build/shot{n}.blend') // 1024, 'KB', flush=True)

"""Colab GPU'sunda calisir. ortam: MOD=hazirla|test|render  KARE=30,150 ya da 1-480  OLCEK ORNEK PARCA"""
import os, subprocess, sys, glob, time, urllib.request
R = "/content/klavye"; V = "5.3.1"; BL = f"/content/blender-{V}-linux-x64/blender"; M = os.environ.get("MOD", "hazirla"); os.makedirs(R + "/build", exist_ok=True)
sh = lambda c, **k: subprocess.run(c, shell=True, text=True, capture_output=True, **k)
WORK = r'''
import bpy, sys, os, time
S = bpy.context.scene; a = sys.argv[sys.argv.index("--") + 1:]; S.render.resolution_percentage = int(a[1]); S.eevee.taa_render_samples = int(a[2]); out = a[3]; os.makedirs(out, exist_ok=True)
fr = [int(x) for x in a[0].split(",")]
try:
    import gpu; print("GPU:", gpu.platform.backend_type_get(), gpu.platform.renderer_get(), flush=True)
except Exception as e: print("gpu?", e, flush=True)
for f in fr:
    p = os.path.join(out, f"{f:04d}.png")
    if os.path.exists(p) and os.path.getsize(p) > 1000: continue
    S.render.use_motion_blur = f not in (119, 120, 179, 180, 239, 240, 374, 375)   # plan gecisi: klavye yer degistirir, cift goruntu olmasin
    t = time.time(); S.frame_set(f); S.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("KARE", f, round(time.time() - t, 2), flush=True)
'''
if M == "hazirla":
    print(sh("nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv").stdout, os.cpu_count(), "cekirdek")
    if not os.path.exists(BL):
        base = f"https://download.blender.org/release/Blender5.3"; F = f"blender-{V}-linux-x64.tar.xz"
        print(sh(f"cd /content && curl -fsSLO {base}/{F} && curl -fsSLO {base}/blender-{V}.sha256 && sha256sum -c --ignore-missing blender-{V}.sha256 && tar -xJf {F} && rm {F}").stdout)
    print(sh("apt-get update -qq; apt-get install -y -qq libegl1 libgl1 libvulkan1 vulkan-tools libxkbcommon0 libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6 libice6 ffmpeg 2>&1 | tail -1").stdout)
    # NVIDIA Vulkan surucusunu tanit (Colab'da ICD dosyasi yok)
    open("/etc/ld.so.conf.d/nv.conf", "w").write("/usr/lib64-nvidia\n"); sh("ldconfig"); os.makedirs("/etc/vulkan/icd.d", exist_ok=True)
    open("/etc/vulkan/icd.d/nvidia_icd.json", "w").write('{"file_format_version":"1.0.0","ICD":{"library_path":"libGLX_nvidia.so.0","api_version":"1.4.303"}}')
    os.makedirs("/usr/share/glvnd/egl_vendor.d", exist_ok=True); open("/usr/share/glvnd/egl_vendor.d/10_nvidia.json", "w").write('{"file_format_version":"1.0.0","ICD":{"library_path":"libEGL_nvidia.so.0"}}')
    print(sh("vulkaninfo --summary 2>&1 | grep -E 'deviceName|driverName|ERROR' ; ls /etc/vulkan/icd.d /usr/share/vulkan/icd.d /usr/share/glvnd/egl_vendor.d 2>&1 | head -30").stdout)
elif M == "kur":      # paketi ac, varliklari indir, sahneyi kur
    print(sh("cd /content && tar -xf paket.tar && cd klavye && python3 fetch_assets.py 2>&1 | tail -2").stdout)
    t = time.time(); q = sh(f"cd {R} && {BL} -b --python-exit-code 1 -P scene.py 2>&1 | grep -v -i deprec | tail -12"); print(q.stdout, round(time.time() - t), "sn")
else:
    open(R + "/work.py", "w").write(WORK); k = os.environ["KARE"]; fr = list(range(int(k.split("-")[0]), int(k.split("-")[1]) + 1)) if "-" in k else [int(x) for x in k.split(",")]
    n = int(os.environ.get("PARCA", 1)); out = R + ("/kareler" if M == "render" else "/test"); be = os.environ.get("ARKA", "vulkan"); env = dict(os.environ)
    if sh("pgrep -fc 'blender.*work.py' | cat").stdout.strip() not in ("0", "1"): sys.exit("ZATEN CALISIYOR: ikinci is bellegi doldurur, baslatilmadi")
    if M == "test": sh(f"rm -rf {out}")
    if M == "render": fr.sort(key=lambda f: ([0, 4, 2, 6, 1, 5, 3, 7].index(f % 8), f))   # once seyrek taslak, sonra aralar
    ps = [subprocess.Popen(f"{BL} -b --gpu-backend {be} {R}/build/sahne.blend -P {R}/work.py -- {','.join(map(str, fr[i::n]))} {os.environ.get('OLCEK', 100)} {os.environ.get('ORNEK', 64)} {out} > {R}/log{i}.txt 2>&1", shell=True, start_new_session=True) for i in range(n)]
    if M == "test":
        for p in ps: p.wait()
        for i in range(n): print(sh(f"grep -E 'GPU|KARE|rror|abort' {R}/log{i}.txt | tail -25").stdout)
        print(sh(f"tail -4 {R}/log0.txt; ls -la {out}").stdout)
    else: print("basladi", len(fr))

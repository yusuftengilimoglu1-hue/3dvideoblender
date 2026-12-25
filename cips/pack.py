"""VM'de: biten kareleri 25'lik paketler halinde pack/ altina koyar."""
import os, time, tarfile
FR = {1: 96, 2: 150, 3: 150, 4: 135, 5: 150, 6: 210, 7: 150, 8: 180, 9: 222}
os.chdir('/content/cips'); os.makedirs('pack', exist_ok=True)
while True:
    for n, e in FR.items():
        for a in range(1, e + 1, 25):
            b = min(e, a + 24); p = f'pack/s{n}_{a:03d}.tar'
            fs = [f'final/s{n}_{f:04d}.png' for f in range(a, b + 1)]
            if not os.path.exists(p) and all(os.path.exists(f) for f in fs):
                with tarfile.open(p + '.tmp', 'w') as t:
                    for f in fs: t.add(f, os.path.basename(f))
                os.replace(p + '.tmp', p)
    time.sleep(10)

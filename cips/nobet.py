import os, time, glob
# Cekirdegi render bitene kadar mesgul tutar; /content/cips/dur dosyasi gelirse cikar (en cok 10 saat)
t0 = time.time()
while time.time() - t0 < 36000 and not os.path.exists('/content/cips/dur'):
    log = open('/content/cips/final.log').read()
    print(time.strftime('%H:%M'), len(glob.glob('/content/cips/final/s*.png')), 'kare', flush=True)
    if 'HEPSI' in log: print('HEPSI BITTI'); break
    time.sleep(120)

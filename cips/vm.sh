#!/bin/bash
# Yeni acilan VM'yi sifirdan kur ve kalan kareleri baslat (kopma sonrasi tek komut)
C=~/.local/bin/colab; set -e; cd "$(dirname "$0")"
ls build/final | sed -E 's/s([0-9])_0*([0-9]+)\.png/\1 \2/' > build/atla.txt
cat > build/setup.sh <<'X'
mkdir -p /content/cips && cd /content/cips && tar xf ../up.tar
nvidia-smi --query-gpu=name --format=csv,noheader
pip install -q uv; uv venv -q --python 3.13 /content/v && uv pip install -q --python /content/v/bin/python bpy==5.2.6
apt-get install -y -q libxi6 libxkbcommon0 libsm6 libxxf86vm1 libgl1 libegl1 libxrender1 libxfixes3 >/dev/null 2>&1
touch final.log; setsid nohup python3 pack.py >/dev/null 2>&1 &
cd /content/cips; setsid nohup bash queue.sh >/dev/null 2>&1 &
echo KURULDU
X
tar cf build/up.tar -C build atla.txt $(cd build; ls shot*.blend) -C .. render.py queue.sh pack.py
timeout 90 $C upload -s ${OTURUM:-cips} build/up.tar /content/up.tar </dev/null | tail -1; timeout 30 $C upload -s ${OTURUM:-cips} build/setup.sh /content/setup.sh </dev/null | tail -1
timeout 30 $C restart-kernel -s ${OTURUM:-cips} </dev/null | tail -1 || true
echo 'import subprocess; subprocess.Popen("bash /content/setup.sh > /content/setup.log 2>&1", shell=True, stdin=subprocess.DEVNULL, start_new_session=True); print("basladi")' | timeout 60 $C exec -s ${OTURUM:-cips} | tail -1

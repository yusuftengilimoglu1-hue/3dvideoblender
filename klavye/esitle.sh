#!/bin/bash
# Biten kareleri paket halinde indirir (oturum koparsa kare kaybolmasin). BEKLE sn arayla, 480 olana dek.
export PATH=$HOME/.local/bin:$PATH; cd "$(dirname "$0")/build"; mkdir -p kareler; n=0
while true; do
  ls kareler | grep -E '^[0-9]{4}\.png$' > var.txt; colab upload -s render var.txt /content/var.txt >/dev/null 2>&1
  cat > es.py <<'P'
import glob, os, subprocess
v = set(open("/content/var.txt").read().split()); y = sorted(os.path.basename(p) for p in glob.glob("/content/klavye/kareler/[0-9][0-9][0-9][0-9].png") if os.path.basename(p) not in v)[:40]
open("/content/y.txt", "w").write("\n".join(y)); subprocess.run("rm -f /content/k.tar; tar -C /content/klavye/kareler -cf /content/k.tar -T /content/y.txt", shell=True); print("YENI", len(y), "CALISAN", subprocess.run("pgrep -fc 'blender.*work.py'", shell=True, capture_output=True, text=True).stdout.strip())
P
  o=$(colab exec -s render --timeout 120 -f es.py 2>&1 | tail -1); y=$(echo "$o" | sed -n 's/YENI \([0-9]*\).*/\1/p')
  if [ "${y:-0}" -gt 0 ]; then rm -f k.tar; timeout 280 colab download -s render /content/k.tar k.tar >/dev/null 2>&1 && tar -xf k.tar -C kareler; rm -f k.tar; fi
  t=$(ls kareler/*.png 2>/dev/null | wc -l); echo "$(date +%T) $o TOPLAM $t"; [ "$t" -ge "${HEDEF:-480}" ] && { echo TAMAM; exit 0; }
  [ "${y:-0}" -lt 40 ] && sleep ${BEKLE:-240}
done

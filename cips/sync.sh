#!/bin/bash
# Yerelde: yeni paketleri indir. sync.sh SURE_SN HEDEF_PAKET
C=~/.local/bin/colab; mkdir -p build/pack build/final; end=$((SECONDS+$1)); bad=0
while [ $SECONDS -lt $end ]; do
  L=$(timeout 40 $C ls -s cips /content/cips/pack </dev/null 2>&1); if echo "$L" | grep -qE '503|rror|not found'; then bad=$((bad+1)); else bad=0; fi
  [ $bad -ge 12 ] && { echo "BAGLANTI YOK: $(echo "$L" | tail -1 | cut -c1-200)"; exit 1; }
  for p in $(echo "$L" | grep -oE 's[0-9]_[0-9]{3}\.tar' | sort -u); do
    [ -f build/pack/$p.ok ] && continue
    timeout 200 $C download -s cips /content/cips/pack/$p build/pack/$p </dev/null >/dev/null 2>&1 && tar xf build/pack/$p -C build/final && touch build/pack/$p.ok; rm -f build/pack/$p
  done
  n=$(ls build/pack/*.ok 2>/dev/null | wc -l); [ $n -ge $2 ] && { echo "TAMAM $n paket"; exit 0; }
  sleep 45
done; echo "SURE DOLDU $(ls build/final | wc -l) kare"

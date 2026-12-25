#!/bin/bash
# Yerelde: yeni paketleri indir. sync.sh SURE_SN HEDEF_KARE
C=~/.local/bin/colab; mkdir -p build/pack build/final; end=$((SECONDS+$1)); bad=0
while [ $SECONDS -lt $end ]; do
  # cekirdegi mesgul tutan istemci dustuyse yeniden baslat
  pgrep -f "exec -s ${OTURUM:-cips} --timeout 0 -f nobet.py" >/dev/null || { nohup setsid $C exec -s ${OTURUM:-cips} --timeout 0 -f nobet.py >> build/nobet.log 2>&1 < /dev/null & }
  L=$(timeout 40 $C ls -s ${OTURUM:-cips} /content/cips/pack </dev/null 2>&1); if echo "$L" | grep -qE '503|rror|not found'; then bad=$((bad+1)); else bad=0; fi
  [ $bad -ge 12 ] && { echo "BAGLANTI YOK: $(echo "$L" | tail -1 | cut -c1-200)"; exit 1; }
  for p in $(echo "$L" | grep -oE 's[0-9]_[0-9]{3}\.tar' | sort -u); do
    [ -f build/pack/$p.ok ] && continue
    timeout 200 $C download -s ${OTURUM:-cips} /content/cips/pack/$p build/pack/$p </dev/null >/dev/null 2>&1 && tar xf build/pack/$p -C build/final && touch build/pack/$p.ok; rm -f build/pack/$p
  done
  n=$(ls build/final | grep -c png); [ $n -ge $2 ] && { echo "TAMAM $n kare"; exit 0; }
  sleep 45
done; echo "SURE DOLDU $(ls build/final | wc -l) kare"

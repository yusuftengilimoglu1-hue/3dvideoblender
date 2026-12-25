#!/bin/bash
# T4 (cips) calisirken 3 dk A100 iste; yalnizca A100 dogrulanirsa T4'u kapat
C=~/.local/bin/colab; L=$(mktemp); end=$((SECONDS+180))
a100(){ $C sessions </dev/null 2>&1 | grep -E '^\[hizli\].*Hardware: A100'; }
while [ $SECONDS -lt $end ]; do
  $C new -s hizli --gpu A100 </dev/null >$L 2>&1; echo "$(date +%T) A100: $(grep -oE 'HTTP [0-9]+|READY' $L | tail -1)"
  if a100; then echo "A100 ACILDI, T4 kapatiliyor"; $C stop -s cips </dev/null 2>&1 | tail -1; break; fi
  sleep 25
done
tail -3 $L; echo ---; $C sessions </dev/null 2>&1 | tail -3; $C usage </dev/null 2>&1 | tail -3

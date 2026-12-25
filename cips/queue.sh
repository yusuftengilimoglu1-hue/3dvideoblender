#!/bin/bash
# VM'de: sahneleri sirayla 2K render al; cokerse kaldigi yerden 3 kez dener
cd /content/cips
for n in 2 3 5 4 1 8 7 9 6; do for t in 1 2 3; do
 while [ ! -f go$n ]; do sleep 5; done
 ESIK=0.1 SEK=6 /content/v/bin/python render.py $n 100 ${SPP:-20} final >> final.log 2>&1 && break; done; done
echo HEPSI >> final.log

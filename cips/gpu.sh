#!/bin/bash
# Tek GPU oturumu ac: 3 dk boyunca L4/G4/A100, sonra 3 dk T4
C=~/.local/bin/colab; L=$(mktemp)
have(){ $C sessions </dev/null 2>&1 | grep -q Hardware; }
try(){ have && return 0; $C new -s cips --gpu $1 </dev/null >$L 2>&1; echo "$(date +%T) $1: $(grep -oE 'HTTP [0-9]+|[Rr]eady|READY' $L | tail -1)"; have; }
loop(){ local end=$((SECONDS+180)); while [ $SECONDS -lt $end ]; do for g in "$@"; do try $g && return 0; [ $SECONDS -ge $end ] && return 1; sleep 25; done; done; return 1; }
loop L4 L4 G4 L4 A100 || { echo "3 dk doldu -> T4"; loop T4; } || echo ACILAMADI
tail -4 $L; $C sessions </dev/null 2>&1 | tail -2; $C usage </dev/null 2>&1 | tail -3

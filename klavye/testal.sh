#!/bin/bash
# paketle + kur + test kareleri: testal.sh KARELER OLCEK ORNEK KLASOR
export PATH=$HOME/.local/bin:$PATH; cd "$(dirname "$0")/.."; 
if [ -z "$ATLA" ]; then bash klavye/paket.sh >/dev/null; colab upload -s render klavye/build/paket.tar /content/paket.tar; klavye/cx.sh kur 2>&1 | grep -E "KAYDED|rror|Trace|sn$"; fi
klavye/cx.sh test "$1" $2 $3 1; mkdir -p "$4"
for f in ${1//,/ }; do g=$(printf %04d $f); colab download -s render /content/klavye/test/$g.png "$4/$g.png" >/dev/null; done; ls "$4"

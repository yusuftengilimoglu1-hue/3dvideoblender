#!/bin/bash
# Acik "render" oturumunda bastan sona: hazirla, kur, render baslat. baslat.sh ORNEK PARCA
export PATH=$HOME/.local/bin:$PATH; cd "$(dirname "$0")/.."; bash klavye/paket.sh >/dev/null
klavye/cx.sh hazirla 2>&1 | grep -E "Tesla|NVIDIA|OK|cekirdek|deviceName"; colab upload -s render klavye/build/paket.tar /content/paket.tar
klavye/cx.sh kur 2>&1 | grep -E "KAYD|rror"; klavye/cx.sh render 1-480 100 ${1:-20} ${2:-2}

#!/bin/bash
# Colab'a gidecek paket: betikler, font, ates kareleri, pcb dokusu (varliklar Colab'da indirilir)
cd "$(dirname "$0")/.." && tar -cf klavye/build/paket.tar klavye/*.py klavye/fonts $(ls -d klavye/build/fire klavye/build/fire_lum.json klavye/build/pcb.png 2>/dev/null) && ls -la klavye/build/paket.tar

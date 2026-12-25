#!/bin/bash
# Colab'da colab_render.py calistirir: cx.sh MOD [KARE] [OLCEK] [ORNEK] [PARCA] [ARKA]
export PATH=$HOME/.local/bin:$PATH; cd "$(dirname "$0")/build"; f=cx_$1_$$.py
echo "import os; os.environ.update(MOD='$1', KARE='$2', OLCEK='${3:-100}', ORNEK='${4:-64}', PARCA='${5:-1}', ARKA='${6:-vulkan}')" > $f; cat ../colab_render.py >> $f
colab exec -s render --timeout 900 -f $f; r=$?; rm -f $f; exit $r

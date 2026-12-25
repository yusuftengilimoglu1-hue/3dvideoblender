#!/bin/bash
# run.sh "5:10,80 6:10,120" ad  -> paralel kur+onizle, tek kagit
PY=../.venv/bin/python
for a in $1; do n=${a%%:*}; f=${a##*:}
 ( [ -z "$NOBUILD" ] && timeout 100 $PY build.py $n > build/b$n.log 2>&1; grep -E 'SHOT|Error|line ' build/b$n.log | tail -5
   timeout 100 $PY preview.py $n $f ${PCT:-20} 10 2>&1 | grep -E 'KARE|Error' ) &
done; wait; $PY sheet.py $2 $1

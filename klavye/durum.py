import subprocess, glob, os, time
R = "/content/klavye"; k = [p for p in glob.glob(R + "/kareler/*.png") if "tmp" not in p]; print("BITEN", len(k), "/480"); 
sh = lambda c: subprocess.run(c, shell=True, text=True, capture_output=True).stdout
print(sh(f"tail -qn 2 {R}/log*.txt; grep -hiE 'error|abort|memory' {R}/log*.txt | tail -5; pgrep -fc work.py; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; free -m | sed -n 2p; df -h /content | tail -1"))

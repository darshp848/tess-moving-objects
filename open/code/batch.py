"""Runs decam.py for many peaks, N at a time, each in its own process and image folder. batch.py N MAXDAY NO NO ..."""
import sys, os, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor
n, md, L = int(sys.argv[1]), sys.argv[2], sys.argv[3:]; W = os.environ['OPEN_WORK']; S = os.environ['S']; here = os.path.dirname(os.path.abspath(__file__))
def one(no):
    if os.path.exists(f'{W}/dec/{no}.json'): return
    d = f'{S}/imgs_{no}'; os.makedirs(d + '/img', exist_ok=True)
    with open(f'{W}/{no}.log', 'w') as f: subprocess.run([sys.executable, here + '/decam.py', no, md], stdout=f, stderr=subprocess.STDOUT, env={**os.environ, 'IMGDIR': d + '/img/'}, timeout=5400)
    shutil.rmtree(d, ignore_errors=True)
with ThreadPoolExecutor(n) as p: list(p.map(one, L))
print('done')

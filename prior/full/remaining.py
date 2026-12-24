import subprocess,time,sys
from pathlib import Path
queue=[(19,False),(23,True),(19,True)]
while queue:
 for sec,hold in list(queue):
  p=Path(f'acquire/s{sec}')/('holdout.json' if hold else 'manifest.json')
  if not p.exists():continue
  print('preparing',sec,hold,flush=True)
  subprocess.run([sys.executable,'prepare.py',str(sec)]+(['hold'] if hold else []),check=True)
  if not hold:subprocess.run([sys.executable,'survey.py',str(sec)],check=True)
  queue.remove((sec,hold))
 time.sleep(2)

from fetch import *
for sec in (23,19):
 dest=Path(f'acquire/s{sec}')
 while not (dest/'manifest.json').exists():time.sleep(3)
 orig=json.loads((dest/'manifest.json').read_text())['frames']
 names=inventory(sec)
 # Hold out exposures 90 minutes later, every second accepted discovery time.
 todo=[names[names.index(row['ffi'])+3] for row in orig[::2] if names.index(row['ffi'])+3<len(names)]
 assert not set(todo).intersection(names[::6])
 with ThreadPoolExecutor(4) as pool:
  good=[r for r in pool.map(grab,[(sec,n) for n in todo]) if r.get('npy')]
 (dest/'holdout.json').write_text(json.dumps({'frames':good,'attempted':len(todo)}))
 print('holdout',sec,len(good),flush=True)


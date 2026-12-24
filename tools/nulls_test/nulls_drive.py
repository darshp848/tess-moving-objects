import subprocess, sys, os, time, json
from pathlib import Path
J=[('s23a',23,1,2,0,512,'slow'),('s19d1',19,1,4,1408,1920,'slow'),('s19d2',19,1,4,512,896,'slow'),('s19d3',19,1,4,0,384,'slow'),('s2',2,1,1,640,1024,'slow'),('s1',1,1,2,384,768,'slow'),('s19b',19,1,2,1152,1536,'fast'),('s50',50,1,2,0,384,'slow'),('s29',29,1,1,512,896,'slow'),('s28',28,1,2,1536,1920,'slow'),('s19a',19,1,1,896,1280,'slow')]
os.environ['PYTHONPATH']=os.getcwd()
py=sys.executable; t0=time.time(); log=lambda *a: print(f'{time.time()-t0:.0f}s',*a,flush=True)
def clean(j):
    n,s,c,k,a,b,m=j; d=Path('data')/n
    if (d/'done').exists() or not (d/'cube.npy').exists(): return
    if not Path(f'known/s{s:04}_c{c}_ccd{k}.json').exists(): return
    log('clean',n); r=subprocess.run([py,'-c',f"from methods import strip\nif __name__=='__main__': strip.clean_strip('{d}','{m}',1)"],stdout=open(d/'clean.log','w'),stderr=subprocess.STDOUT)
    if r.returncode==0: (d/'done').touch(); (d/'cube.npy').unlink(); log('cleaned',n)
    else: log('FAIL clean',n,open(d/'clean.log').read()[-500:])
while not Path('data/s23a/cube.npy').exists(): time.sleep(2)
for j in J:
    n,s,c,k,a,b,m=j; d=Path('data')/n
    if not (d/'cube.npy').exists() and not (d/'done').exists():
        log('load',n); d.mkdir(exist_ok=True); r=subprocess.run([py,'-m','methods.strip',*map(str,(s,c,k,a,b)),str(d)],stdout=open(d/'load.log','w'),stderr=subprocess.STDOUT)
        if r.returncode: log('FAIL load',n,open(d/'load.log').read()[-500:])
    for q in J: clean(q)
while not all((Path('data')/j[0]/'done').exists() for j in J) and time.time()-t0<3600:
    time.sleep(5)
    for q in J: clean(q)
log('all done')

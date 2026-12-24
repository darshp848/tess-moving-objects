"""Vet one finished survey field with separate code: every forward peak at z >= 7.5 that passes the cuts and is not a known object.
usage: vetfield.py SECTOR CAM CCD PART [zmin] [all]      ('all' also checks known ones and the strongest reversed peaks, as a control)
Downloads the CCD again, cleans only the rows needed, runs check.py on each track. Writes results/part-PART/evet_sSSSS_C_D.json"""
import sys,json,os,subprocess,shutil
import numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent; R=H.parents[1]; PY=sys.executable
s,c,d=map(int,sys.argv[1:4]); part=sys.argv[4]; zmin=float(sys.argv[5]) if len(sys.argv)>5 else 7.5; full='all' in sys.argv
n=f's{s:04}_{c}_{d}'; W=Path(f'/root/work/e_{n}'); out=[]
def run(cmd,**env):
    r=subprocess.run(['nice','-n','10',PY,*map(str,cmd)],cwd=H,env={**os.environ,'OPENBLAS_NUM_THREADS':'1',**env},capture_output=True,text=True)
    if r.returncode: raise SystemExit(f'{cmd[0]} failed: '+r.stderr[-600:])
for mode,sfx,win in (('fast','','3.5'),('slow','_slow','9')):
    f=R/f'results/part-{part}/{n}{sfx}.json'
    if not f.exists(): continue
    j=json.load(open(f)); P=[]; g=f.with_name(f.stem+'_known.json'); m=[]
    if g.exists(): m=[(c['x'],c['y']) for c in json.load(open(g))['fwd'] if any(o['cls']=='MATCH' for o in c['objects'])]   # matched by tool D: no need
    for k in ('fwd','rev'):
        q=[h for h in j['peaks'][k] if h.get('good',True)]
        q=[h for h in q if h['z']>=zmin and (full or not (h.get('known') or any(abs(h['x']-x)<1 and abs(h['y']-y)<1 for x,y in m)))] if k=='fwd' else (q[:3] if full else [])
        P+=[(k,h) for h in q]
    if not P: print(mode,'nothing at or above',zmin); continue
    if not (W/'bins.json').exists(): run(['load.py',s,c,d,W]); run(['ephem.py',W])
    tl=set()   # tiles within 45 px of the paths (straight line through start, middle, end) and all that the noise scale needs near the middle
    for _,h in P:
        (ax,ay),(bx,by)=h['ends'][0],h['ends'][1]
        for (px,py),(qx,qy) in (((ax,ay),(h['x'],h['y'])),((h['x'],h['y']),(bx,by))):
            for u in np.linspace(0,1,40):
                X,Y=px+u*(qx-px),py+u*(qy-py)
                for dx in (-45,0,45):
                    for dy in (-45,0,45):
                        if 0<=X+dx<2048 and 0<=Y+dy<2048: tl.add((int(Y+dy)//128*128,int(X+dx)//128*128))
    run(['clean.py',W],TILES=';'.join(f'{a}_{b}' for a,b in sorted(tl)),WIN=win,WORKERS='3',MINFREE='4')
    for i,(k,h) in enumerate(P):
        o=R/f'results/part-{part}/evet_{n}_{mode}_{k}_{h["x"]:.0f}_{h["y"]:.0f}'
        try: run(['check.py',W,o,'--track',h['x'],h['y'],j['tref'],h['vx'],h['vy'],'--box','5','--drate','.3'])
        except SystemExit as e: out.append(dict(mode=mode,dir=k,x=h['x'],y=h['y'],z=h['z'],error=str(e)[-200:])); print(out[-1]); continue
        v=json.load(open(str(o)+'.json')); a=v['forward']; qs=a['quarters_raw']; sup=a['sn']>=6 and max(qs)<=.6*sum(qs); os.remove(str(o)+'.json')
        out.append(dict(mode=mode,dir=k,x=round(h['x'],1),y=round(h['y'],1),vx=round(h['vx'],2),vy=round(h['vy'],2),z=round(h['z'],2),known=[q['name'] for q in h.get('known') or []],e_sn=a['sn'],e_local=a['sn_local'],quarters_raw=qs,flux=a['flux'],opposite=v['reversed']['sn'],supported=bool(sup)))
        print(mode,k,{q:out[-1][q] for q in ('x','y','vx','vy','z','known','e_sn','e_local','quarters_raw','opposite','supported')},flush=True)
json.dump(out,open(R/f'results/part-{part}/evet_{n}.json','w'),indent=0)
if W.exists(): shutil.rmtree(W)

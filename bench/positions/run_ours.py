#!/usr/bin/env python3
"""Runs our two measuring codes unchanged: mpc/code/a24/{m24,run}.py and mpc/code2/a24_measure.py of branch mpc-2 (taken with `git show`).
Only the input lists and the image folder are ours to give. usage: run_ours.py LIST.csv WORKDIR CODEDIR"""
import sys,os,csv,json,time,shutil,traceback
os.environ['OMP_NUM_THREADS']='1'; L=list(csv.DictReader(open(sys.argv[1]))); W=os.path.abspath(sys.argv[2]); C=os.path.abspath(sys.argv[3]); S=W+'/s/shared/img/'; os.makedirs(W+'/s/shared',exist_ok=True); os.makedirs(W+'/s/a24',exist_ok=True); os.environ['MPC_CACHE']=S
if not os.path.exists(S.rstrip('/')): os.symlink(W+'/img',S.rstrip('/'))
if not os.path.exists(W+'/de440s.bsp'): os.symlink('/home/user/tess_cache/known/de440s.bsp',W+'/de440s.bsp')
pre={l['id']:dict(id='decam-'+l['image'],lay='ls-dr10',filt=l['band'],ra=float(l['ra']),dec=float(l['dec']),image=l['id']) for l in L}
json.dump(pre,open(W+'/s/a24/pre.json','w')); json.dump({k:[] for k in pre},open(W+'/s/a24/others.json','w')); sys.path.insert(0,C); sys.argv=['run.py']
import run as R1, a24_measure as R2
os.makedirs(W+'/s/c2',exist_ok=True); gz=R1.f
for k,o in pre.items():
    t=time.time(); g=gz.gaia(o['ra'],o['dec'])
    a,r=R1.one(k); t1=time.time()-t; f=f'{W}/s/c2/{k}.json'
    if not os.path.exists(f):
        try: q,_=R2.measure(dict(image=k,ra=o['ra'],dec=o['dec'],gaia=g,paths=[S+f"{o['id']}_{x}.fits" for x in('image','dq','iv')])); q.pop('psf',None)
        except Exception as e: q=dict(image=k,fail='error: '+repr(e)[:200]); traceback.print_exc()
        json.dump(q,open(f,'w'),default=float)
    q=json.load(open(f)); print(k,o['id'],'C1',(r or {}).get('fail') or ('error' if r is None else 'S/N %.1f err %.3f %.3f n %d'%(r['sn'],*r['rms'],r['n_gaia'])),'| C2',q.get('fail') or 'S/N %.1f err %.3f %.3f n %d'%(q['sn'],q['rms_ra'],q['rms_dec'],q['n_gaia']),'%.0f+%.0fs'%(t1,time.time()-t-t1),flush=True)

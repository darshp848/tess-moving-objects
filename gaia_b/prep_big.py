"""prep.py for a region too large for memory: split by declination into strips, drop repeats in each, join.
usage: prep_big.py regdir scanlawdir gaia_vec.txt out.npz nstrips tmpdir"""
import sys,os,glob,subprocess,shutil,numpy as np
from concurrent.futures import ThreadPoolExecutor
reg,sl,vec,out,n,tmp=sys.argv[1:7]; n=int(n); here=os.path.dirname(os.path.abspath(__file__)); fs=sorted(f for f in glob.glob(reg+'/*.npz') if '.tmp.' not in f)
smp=np.concatenate([np.load(f)['dec'][::997] for f in fs]); smp=smp[np.isfinite(smp)]; ed=np.quantile(smp,np.linspace(0,1,n+1)); ed[0]-=1;ed[-1]+=1; pad=1/3600.
for k in range(n): os.makedirs(f'{tmp}/{k}',exist_ok=True)
def sp(f):
    d=np.load(f); d={q:d[q] for q in d.files}; b=os.path.basename(f)
    for k in range(n):
        m=(d['dec']>=ed[k]-pad)&(d['dec']<ed[k+1]+pad)
        if m.any(): np.savez(f'{tmp}/{k}/{b}',**{q:v[m] for q,v in d.items()})
def sp1(f): sp(f); os.path.realpath(f).startswith(os.path.realpath(reg)) and os.remove(f)   # source days are re-downloadable
with ThreadPoolExecutor(3) as ex: list(ex.map(sp1,fs))
P=[]
for k in range(n):
    subprocess.run([sys.executable,here+'/prep.py',f'{tmp}/{k}',sl,vec,f'{tmp}/s{k}.npz'],check=True); shutil.rmtree(f'{tmp}/{k}')
    d=dict(np.load(f'{tmp}/s{k}.npz')); m=(d['dec']>=ed[k])&(d['dec']<ed[k+1]); P.append({q:v[m] for q,v in d.items()}); os.remove(f'{tmp}/s{k}.npz')
D={q:np.concatenate([p[q] for p in P]) for q in P[0]}; o=np.argsort(D['tid'],kind='stable'); np.savez(out,**{q:v[o] for q,v in D.items()}); print('total left',len(o))

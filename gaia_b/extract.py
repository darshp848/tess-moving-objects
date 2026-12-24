"""Pull all on-board detections inside an ecliptic box from the remote parquet
files, reading only the pages for the times when Gaia crossed the box.
usage: extract.py cross.npy l0 l1 b0 b1 sizes.txt outdir     (resumable, one npz per day)"""
import sys, os, re, time, numpy as np, datafusion as dfn
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datafusion.object_store import Http
sys.path.insert(0,os.path.dirname(__file__)); from scan import ecl, REV
HOST="cdn.gea.esac.esa.int"; ROOT=f"https://{HOST}/Gaia/gdr4/Auxiliary/OnboardDetectionAfXp/"
cross=np.load(sys.argv[1]); l0,l1,b0,b1=map(float,sys.argv[2:6]); out=sys.argv[7]; os.makedirs(out,exist_ok=True)
files=defaultdict(list)
for ln in open(sys.argv[6]):
    p=ln.split('\t')[0][2:]; m=re.search(r'rev(\d+)-(\d+)_',p); files[int(m[1])].append(p)
starts=np.array(sorted(files))
day=starts[np.searchsorted(starts,cross//REV,side='right')-1]
def one(d):
    fn=f"{out}/{d:05d}.npz"
    if os.path.exists(fn): return d,0,0
    c=np.unique(cross[day==d]); cut=np.where(np.diff(c)>15e9)[0]
    a=np.r_[c[0],c[cut+1]]-10e9; z=np.r_[c[cut],c[-1]]+10e9
    w=" or ".join(f"(transit_id between {int(x//204800)<<17} and {int(y//204800)<<17})" for x,y in zip(a,z))
    for att in range(5):
        try:
            ctx=dfn.SessionContext(); ctx.register_object_store("https://",Http("https://"+HOST),HOST)
            T=[]
            for p in files[d]:
                ctx.register_parquet("t",ROOT+p)
                T+=ctx.sql(f"select transit_id,ra_low_precision,dec_low_precision,g_mag,virtual_object_flag from t where {w}").collect()
                ctx.deregister_table("t")
            break
        except Exception as e:
            err=str(e)[:200]; time.sleep(3*2**att)
    else: return d,-1,err
    if not T: np.savez(fn,tid=np.zeros(0,np.int64),ra=np.zeros(0,np.float32),dec=np.zeros(0,np.float32),g=np.zeros(0,np.int16),v=np.zeros(0,np.int8)); return d,0,0
    g=lambda k:np.concatenate([b.column(k).to_numpy(zero_copy_only=False) for b in T])
    tid,ra,dec,mag,v=(g(k) for k in range(5)); n=len(tid)
    l,b=ecl(ra.astype(float),dec.astype(float)); m=((l-l0)%360<=l1-l0)&(b>=b0)&(b<=b1)
    np.savez(fn+'.tmp.npz',tid=tid[m],ra=ra[m],dec=dec[m],g=mag[m].astype(np.int16),v=v[m].astype(np.int8)); os.replace(fn+'.tmp.npz',fn)
    return d,n,int(m.sum())
days=np.unique(day); t=time.time(); bad=0; tot=0
with ThreadPoolExecutor(3) as ex:
    for i,(d,n,k) in enumerate(ex.map(one,days)):
        if n<0: bad+=1; print('FAIL',d,k,flush=True); continue
        tot+=k
        if i%20==0: print(i,len(days),d,'rows',tot,round(time.time()-t),'s',flush=True)
print('done days',len(days),'bad',bad,'rows',tot,round(time.time()-t),'s')

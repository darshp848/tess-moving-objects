"""Rows 1632 to 2047 of Sector 11 cam 1 ccd 4 only, same steps as search/load.py. Sparse full-size cube."""
import sys,json,time,re; sys.path.insert(0,'/home/user/tess-moving-objects')
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from search import load, known
from datetime import datetime
from scipy.ndimage import median_filter
Y0=1120; H=704
d=Path('/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s11/s0037_1_2'); d.mkdir(exist_ok=True)
t0=time.time(); keys=load.frames(37,1,2); n=len(keys); print(n,'frames',flush=True)
# find data offset once
raw=load.get(load.B+keys[n//2],headers={'Range':'bytes=0-287999'}).content
p=0; 
def hend(b,p):
    while p<len(b):
        blk=b[p:p+2880]; p+=2880
        if any(blk[i:i+80].rstrip()==b'END' for i in range(0,2880,80)): return p
e1=hend(raw,0); e2=hend(raw,e1); print('data offset',e1,e2,flush=True)
from astropy.io import fits
def grab(k):
    b=load.get(load.B+k,headers={'Range':'bytes=0-34559'}).content
    e2=hend(b,e1); h=fits.Header.fromstring(b[e1:e2].decode('latin1')); 
    assert (h['SCCSA'],h['SCCED'],h['SCIROWS'],h['SCIROWE'],h['NAXIS1'])==(45,2092,1,2048,2136)
    info=dict(btjd=(h['TSTART']+h['TSTOP'])/2,q=int(h['DQUALITY']))
    if info['q']&load.BADBITS: return info,None,None
    a=e2+Y0*2136*4; r=load.get(load.B+k,headers={'Range':f'bytes={a}-{a+H*2136*4-1}'}).content
    A=np.frombuffer(r,'>f4').reshape(H,2136)[:,44:2092].astype('f4')
    if np.isfinite(A).mean()<.95: return info,None,None
    return info,np.nan_to_num(A),h
mid=next(x for x in (grab(keys[j]) for j in range(n//3,n)) if x[1] is not None); ref=mid[1]; h=mid[2]
hours=1.; step=max(1,int(round(hours/(24*(float(h['TSTOP'])-float(h['TSTART']))))))
T=np.array([datetime.strptime(re.search(r'tess(\d{13})-',k)[1],'%Y%j%H%M%S').timestamp()/86400 for k in keys])
grp=np.floor((T-T[0])/(hours/24)+.25).astype(int); bins=[np.where(grp==g)[0] for g in np.unique(grp)]
cube=np.lib.format.open_memmap(d/'cube.npy',mode='w+',dtype='f2',shape=(len(bins),2048,2048))
def bg(D,m=32):
    a,b=H//m,2048//m; s=D.reshape(a,m,b,m).transpose(0,2,1,3)[:,:,::2,::2].reshape(a,b,-1); g=median_filter(np.median(s,2),3,mode='nearest')
    def ax(c,N): x=np.clip((np.arange(N)+.5)/m-.5,0,c-1); i=np.minimum(x.astype(int),c-2); return i,(x-i).astype('f4')
    i,f=ax(a,H); r=g[i]*(1-f[:,None])+g[i+1]*f[:,None]; j,f=ax(b,2048); return g,r[:,j]*(1-f)+r[:,j+1]*f
def one(b):
    acc=0;ts=[];g_=0;nz=[]
    for j in bins[b]:
        i,A,_=grab(keys[j])
        if A is None: continue
        D=A-ref; g,E=bg(D); D-=E; acc=acc+D; g_=g_+g; ts.append(i['btjd']); nz.append(float(1.4826*np.median(abs(D[::8,::8]))))
    if not ts: return None
    m=len(ts); cube[b,Y0:Y0+H]=np.clip(acc/m,-6e4,6e4); g=g_/m
    return dict(bin=b,btjd=float(np.mean(ts)),n=m,bg=float(np.median(g)),bgmax=float(g.max()),noise=float(np.median(nz)))
out=[]
with ThreadPoolExecutor(4) as p:
    for i,o in enumerate(p.map(one,range(len(bins)))):
        out.append(o)
        if i%40==0: print(f'{time.time()-t0:.0f}s bin {i}/{len(bins)}',flush=True)
json.dump(dict(sector=37,cam=1,ccd=2,hours=1.,frames=n,bins=[o for o in out if o],wcs=h.tostring(sep='\n')),open(d/'meta.json','w'))
print('done',time.time()-t0,'ref median',np.median(ref))

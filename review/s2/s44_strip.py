"""Own strip of Sector 44 camera 1 CCD 4 in 1 h bins (rows 1180-1720, trimmed columns 300-540)."""
import sys,re,json,time,numpy as np,threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from strip import ls,get,B
OUT='/home/user/work-r/s44/'; import os; os.makedirs(OUT,exist_ok=True)
Y0,Y1=1180,1720; X0,X1=300+44,540+44
days=[d for y in ls('tess/public/ffi/s0044/','/') for d in ls(y,'/')]
keys=sorted(k for d in days for k in ls(f'{d}1-4/') if k.endswith('ffic.fits')); N=len(keys); print(N,'frames',flush=True)
G=6; nb=(N+G-1)//G; acc=np.zeros((nb,Y1-Y0,X1-X0),'f4'); cnt=np.zeros(nb,int); tsum=np.zeros(nb); bsum=np.zeros(nb); cards=[None]*nb; lock=threading.Lock(); t0=time.time(); done=[0]
def job(i):
    h=get(B+keys[i],headers={'Range':'bytes=0-20159'}).content.decode('ascii','replace'); c={}
    for j in range(2880,20160,80):
        x=h[j:j+80]
        if x[8]=='=': c[x[:8].strip()]=x[10:].split('/')[0].strip().strip("'").strip()
    done[0]+=1
    if done[0]%300==0: print(done[0],round(time.time()-t0),'s',flush=True)
    if int(c.get('DQUALITY','1'))!=0 or 'SIP' not in c.get('CTYPE1',''): return
    assert int(c['NAXIS1'])==2136
    a=20160+Y0*2136*4; b=20160+Y1*2136*4-1
    d=np.frombuffer(get(B+keys[i],headers={'Range':f'bytes={a}-{b}'}).content,'>f4').reshape(Y1-Y0,2136)[:,X0:X1].astype('f4')
    if not np.isfinite(d).all() or np.abs(d).max()==0: return
    with lock:
        k=i//G; acc[k]+=d; cnt[k]+=1; tsum[k]+=(float(c['TSTART'])+float(c['TSTOP']))/2; bsum[k]+=float(c['BARYCORR'])
        if cards[k] is None: cards[k]=c
with ThreadPoolExecutor(8) as p: list(p.map(job,range(N)))
ok=cnt>=3; cube=(acc[ok]/cnt[ok,None,None]).astype('f4'); np.save(OUT+'strip.npy',cube)
json.dump(dict(btjd=list(tsum[ok]/cnt[ok]),bc=list(bsum[ok]/cnt[ok]),n=[int(x) for x in cnt[ok]],cards=[c for c,o in zip(cards,ok) if o],Y0=Y0,X0=X0),open(OUT+'meta.json','w'))
print('done',cube.shape,'bins; frames used',int(cnt.sum()),flush=True)

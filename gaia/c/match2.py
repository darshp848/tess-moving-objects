"""batch matcher: all crossings of a list of objects, one pass over the files.
usage: match2.py BATCH  (objects from BATCH.lst; result m2/BATCH/<file>.npz with near, act)"""
import sys;sys.path.insert(0,'code')
from mrange import *
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
P=[];SZ=[]
for l in open('sizes.txt'):
    if '.parquet' in l:p,s=l.split();P.append(p[2:]);SZ.append(int(s))
R=10.;W=int(.8e9/204800)*131072
def rowof(F,ac):return int(np.clip(np.floor(((.2755 if F==0 else .4062)-ac)/.0990)+1,1,7))
def dend(x,k,do):
    s=slot(k);return int(x[s][x[s+2]==do].min())   # the dictionary ends where the first page starts
def job(a):
    b,i,c=a;f=f'm2/{b}/{i:05d}.npz'
    if os.path.exists(f):return 0
    x=np.load(f'idx/{i:05d}.npy');u=BASE+P[i];t=(c[:,1]/204800).astype(np.int64)*131072
    J=[np.flatnonzero((x[0]<=q+W)&(x[1]>=q-W)) for q in t];need=set(int(j) for k in J for j in k)
    R_=[]
    for j in need:
        for k in('tid','ra','dec','g'):
            o,s,do=(int(v) for v in x[slot(k):slot(k)+3,j]);R_.append((o,o+s))
            if do:R_.append((do,dend(x,k,do)))
    if not need:np.savez(f,near=np.zeros((0,5)),tid=np.zeros(0,np.int64),act=np.zeros((len(c),4),int),id=c[:,0]);return len(c)
    d=many(u,R_,SZ[i]);dc={};pg={}
    for j in need:
        r={}
        for k in('tid','ra','dec','g'):
            o,s,do=(int(v) for v in x[slot(k):slot(k)+3,j]);dic=None
            if do:
                if do not in dc:dc[do]=dictionary(d[(do,dend(x,k,do))],DT[k])
                dic=dc[do]
            r[k]=decode(d[(o,o+s)],DT[k],dic)
        pg[j]=r
    near=[];tids=[];act=[]
    for q,cc,js in zip(t,c,J):
        ident,ob,F,ra,de,ac=cc[:6];F=int(F);n=[0,0,0,len(js)]
        for j in js:
            r=pg[int(j)];tid=r['tid'];m=np.abs(tid-q)<=W;same=((tid>>15)&3)==F;row=(tid>>12)&7
            n[0]+=int((m&same&(row==rowof(F,ac))).sum());n[1]+=int((m&same).sum());n[2]+=int(m.sum())
            k=np.flatnonzero(m&same);dx=((r['ra'][k]-ra+180)%360-180)*np.cos(np.radians(de))*3600;dy=(r['dec'][k]-de)*3600;h=np.hypot(dx,dy)<R
            for a1,b1,z in zip(dx[h],dy[h],k[h]):near.append((ident,a1,b1,r['g'][z],q));tids.append(tid[z])
        act.append(n)
    np.savez(f+'.tmp.npz',near=np.array(near,float).reshape(-1,5),tid=np.array(tids,np.int64),act=np.array(act),id=c[:,0]);os.replace(f+'.tmp.npz',f)
    return len(c)
if __name__=='__main__':
    b=sys.argv[1];os.makedirs(f'm2/{b}',exist_ok=True)
    if not os.path.exists(f'm2/{b}.npy'):
        L=[]
        for sp in open(b+'.lst').read().split():
            c=np.load(f'cross/{sp}.npy')
            if not len(c):continue
            z=c[:,4];o=np.where(c[:,1]==0,(z>-.42)&(z<.284),(z>-.291)&(z<.414))&(c[:,7]>5.3)&(c[:,7]<31)&(c[:,6]<23.2)
            L.append(np.c_[np.full(o.sum(),float(sp)),c[o]])
        L=np.concatenate(L);L=L[np.argsort(L[:,1])];np.save(f'm2/{b}.npy',L)
    L=np.load(f'm2/{b}.npy');C=np.c_[np.arange(len(L)),L[:,1:]];print(len(L),'crossings',len(np.unique(L[:,0])),'objects',flush=True)
    lo=[];hi=[]
    for i in range(len(P)):
        x=np.load(f'idx/{i:05d}.npy',mmap_mode='r');lo.append(x[0,0]);hi.append(x[1,-1])
    t=(C[:,1]/204800).astype(np.int64)*131072
    jobs=[]
    for i in range(len(P)):
        a=np.searchsorted(t,lo[i]-W);e=np.searchsorted(t,hi[i]+W)
        if e>a:jobs.append((b,i,C[a:e]))
    print(len(jobs),'files',flush=True);t0=time.time();n=0
    with ProcessPoolExecutor(int(os.environ.get('NW','8')),mp_context=mp.get_context('spawn')) as ex:
        for k,m in enumerate(ex.map(job,jobs)):
            n+=m
            if k%100==0:print(k,n,round(time.time()-t0),flush=True)
    print('done',round(time.time()-t0))

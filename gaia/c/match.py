"""look up the detections at the predicted time and place of each crossing. Output match/<spkid>.npz
near: crossing#, dRAcosDec, dDec (arcsec), g_mag; tid: transit_id; act: per crossing counts within 0.8 s: same fov+row, same fov, all; files covering"""
import sys;sys.path.insert(0,'code')
from pqpage import *;import glob
from concurrent.futures import ThreadPoolExecutor
P=[l.split('\t')[0][2:] for l in open('sizes.txt') if '.parquet' in l]
FI={}
def files():
    for f in glob.glob('idx/*.npy'):
        i=int(f[4:9])
        if i not in FI:
            x=np.load(f);FI[i]=(x[0,0],x[1,-1],x)
    k=sorted(FI);return np.array(k),np.array([FI[i][0] for i in k]),np.array([FI[i][1] for i in k])
R=float(os.environ.get('R','10'));W=.8;VMAX=float(os.environ.get('VMAX','99'))
LIM=[(-.420,.284),(-.291,.414)]
def rowof(F,ac):
    top=.2755 if F==0 else .4062
    return int(np.clip(np.floor((top-ac)/.0990)+1,1,7))
def one(c,K,lo,hi):
    ob,F,ra,de,ac=c[:5];F=int(F);w=int(W*1e9/204800)*131072;t=int(ob/204800)*131072
    fs=K[(lo<=t+w)&(hi>=t-w)];n=[0,0,0,len(fs)];out=[]
    for i in fs:
        x=FI[i][2]
        for j in np.flatnonzero((x[0]<=t+w)&(x[1]>=t-w)):
            r=fetch(P[i],x[:,j],('tid','ra'));tid=r['tid'];m=np.abs(tid-t)<=w;same=((tid>>15)&1)==F;row=(tid>>12)&7
            n[0]+=int((m&same&(row==rowof(F,ac))).sum());n[1]+=int((m&same).sum());n[2]+=int(m.sum())
            dx=((r['ra']-ra+180)%360-180)*np.cos(np.radians(de))*3600;m&=same&(np.abs(dx)<R)
            if m.any():
                q=fetch(P[i],x[:,j],('dec','g'));dy=(q['dec']-de)*3600;m&=np.hypot(dx,dy)<R
                out+=[(a,b,int(g),int(k)) for a,b,g,k in zip(dx[m],dy[m],q['g'][m],tid[m])]
    return n,out
def obj(sp,K,lo,hi,ex):
    c=np.load(f'cross/{sp}.npy')
    ok=np.array([LIM[int(x[1])][0]<x[4]<LIM[int(x[1])][1] and x[6]<VMAX and x[7]>5.3 for x in c],bool) if len(c) else np.zeros(0,bool);c=c[ok]
    r=list(ex.map(lambda x:one(x,K,lo,hi),c))
    near=[(i,)+q for i,z in enumerate(r) for q in z[1]]
    np.savez(f'match/{sp}.npz',c=c,act=np.array([z[0] for z in r]).reshape(-1,4),near=np.array([q[:4] for q in near],float).reshape(-1,4),tid=np.array([q[4] for q in near],dtype=np.int64))
if __name__=='__main__':
    os.makedirs('match',exist_ok=True);t0=time.time();n=0;nc=0
    lst=[int(s) for s in open(sys.argv[1]).read().split()] if len(sys.argv)>1 else None
    with ThreadPoolExecutor(8) as ex:
        while 1:
            K,lo,hi=files()
            todo=lst if lst else [int(f[6:-4]) for f in sorted(glob.glob('cross/*.npy'),key=os.path.getmtime)]
            for sp in todo:
                if os.path.exists(f'match/{sp}.npz') or not os.path.exists(f'cross/{sp}.npy'):continue
                obj(sp,K,lo,hi,ex);n+=1;nc+=len(np.load(f'match/{sp}.npz')['c'])
                if n%20==1:print(n,sp,nc,round(time.time()-t0,1),flush=True)
            if len(sys.argv)>1:break
            time.sleep(20)

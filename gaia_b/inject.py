"""Injections for the independent linker. Synthetic objects get detections where the log shows that Gaia really looked
(raw rows, stars included, near the predicted place in that crossing), thinned with a detection chance p(G), 0.05 arcsec noise,
then go through clump cut, pairs and both linkers together with the real detections.
usage: inject.py S tag n seed out.json l0 l1 b0 b1 pdet.csv [merged.npz [only]]"""
import sys,glob,json,time,pickle,os,numpy as np
import tracklets,clean,link
from both import both,ok
from scan import ecl
from scipy.interpolate import CubicSpline
CELL=0.02
def coverage(S,tag,l0,b0,fn):
    if os.path.exists(fn): z=np.load(fn); return z['key'],z['n'],z['t']
    K=[];N=[];T=[]
    for f in sorted(glob.glob(f'{S}/reg{tag}/*.npz')):
        if '.tmp.' in f: continue
        d=np.load(f); tid=d['tid']; l,b=ecl(d['ra'].astype(float),d['dec'].astype(float)); q=(tid>>17)*204800//3_600_000_000_000   # hour of on-board time
        x=np.nan_to_num(((l-l0)%360)/CELL,nan=9e3).astype(np.int64);y=np.nan_to_num((b-b0)/CELL,nan=0).astype(np.int64);k=q*(1<<24)+x*4096+y
        o=np.argsort(k);u,s,n=np.unique(k[o],return_index=True,return_counts=True);K.append(u);N.append(n);T.append(np.add.reduceat(((tid>>17)*204800/1e9)[o],s)/n)
    K,N,T=map(np.concatenate,(K,N,T)); np.savez(fn,key=K,n=N.astype(np.int32),t=T); return K,N,T
def orbits(n,rng,l0,l1,b0,b1,pl,obs_t):
    """bound orbits whose barycentric direction is in the box at a random time; r log-uniform 5.5-30 au"""
    out=[]
    while len(out)<n:
        r=np.exp(rng.uniform(np.log(5.5),np.log(30)));l=np.radians(rng.uniform(l0,l1));b=np.arcsin(rng.uniform(np.sin(np.radians(b0)),np.sin(np.radians(b1))))
        u=np.array([np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b)]); e=min(abs(rng.normal(0,.3)),.8); v=np.sqrt(link.MU/r*rng.uniform(1-e,1+e)); az=np.arctan2(rng.normal(0,.35),1)
        E=np.array([-np.sin(l),np.cos(l),0]);N=np.cross(u,E); fr=rng.uniform(-1,1)*min(e,.6); w=np.sqrt(1-fr*fr); out.append((r,r*u,v*(w*np.cos(az)*E+w*np.sin(az)*N+fr*u),rng.uniform(*obs_t)))
    return out
if __name__=='__main__':
    S,tag,n,seed,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; l0,l1,b0,b1=map(float,sys.argv[6:10]); t0=time.time()
    K,N,T=coverage(S,tag,l0,b0,f'{S}/out/cov{tag}.npz'); print('coverage cells',len(K),round(time.time()-t0),'s',flush=True)
    p=dict(np.load(f'{S}/out/p{tag}.npz')); pl=np.load(f'{S}/dl/planets.npz'); tp0=float(pl['t0']);pos=np.ascontiguousarray(pl['pos']);gm=pl['gm']; rng=np.random.default_rng(seed)
    ob=(p['tid']>>17)*204800/1e9; m=np.linspace(0,len(ob)-1,20000).astype(int); m=m[np.r_[True,np.diff(ob[m])>0]]; tojd=lambda x:np.interp(x,ob[m],p['jd'][m])
    vec=open(f'{S}/dl/gaia_vec.txt').read();L=vec[vec.index('$$SOE')+6:vec.index('$$EOE')].strip().split('\n');V=np.array([[float(l.split(',')[i]) for i in (0,2,3,4)] for l in L]);G=CubicSpline(V[:,0],V[:,1:])
    hours=np.unique(K>>24); th=tojd(hours*3600.+1800.); Rh=G(th)
    pd=np.genfromtxt(sys.argv[10],delimiter=',',names=True); pn=pd.dtype.names
    det=lambda g:np.interp(g,pd[pn[0]],pd[pn[1]])
    X={k:[] for k in ('ra','dec','jd','g','tid','obj')}; objs=orbits(n,rng,l0,l1,b0,b1,pl,(th[0]+100,th[-1]-100)); Gm=rng.uniform(18.5,20.9,n); scans=np.zeros(n,int); sv=[]
    for a,(r,x,v,tx) in enumerate(objs):
        k=int(round((tx-tp0)/2)); s=np.r_[x,v]; nb_=int((tp0+2*k-th[0])/4)+2;nf=int((th[-1]-tp0-2*k)/4)+2; tab=link.table(s,k,nb_,nf,pos,gm);tb=tp0+2*k-4*nb_
        f=(th-10/173.-tb)/4;i=np.floor(f).astype(int);w=(f-i)[:,None];P=tab[i,:3]*(1-w)+tab[i+1,:3]*w-Rh;q=np.linalg.norm(P,axis=1);l=np.degrees(np.arctan2(P[:,1],P[:,0]))%360;b=np.degrees(np.arcsin(P[:,2]/q)); lx=(l-l0)%360
        c=np.where((lx<l1-l0)&(b>b0)&(b<b1))[0]; ts=[]
        for h in c:
            cx=int(lx[h]/CELL);cy=int((b[h]-b0)/CELL);tot=0;st=0.
            for dx in (-1,0,1):
                ky=hours[h]*(1<<24)+(cx+dx)*4096+cy-1;j=np.searchsorted(K,ky)
                while j<len(K) and K[j]<=ky+2: tot+=N[j];st+=N[j]*T[j];j+=1
            if tot>=3: ts.append(st/tot)
        ts=np.array(ts); 
        if len(ts)>1: ts=ts[np.r_[True,np.diff(ts)>1500]]
        for z in range(1,len(ts)):      # Gaia's two fields repeat after exactly 1.7761 or 4.2276 h
            for D in (6393.96,15219.4):
                if abs(ts[z]-ts[z-1]-D)<40: ts[z]=ts[z-1]+D
        scans[a]=len(ts); hit=ts[rng.random(len(ts))<det(Gm[a])]; jd=tojd(hit) if len(hit) else np.zeros(0); sv.append(len(np.unique(np.round(jd/3))))
        for h,t in zip(hit,jd):
            u=np.empty(3); link.direc(tab,tb,t,G(t),u); e=tracklets.EPS; y,z=u[1]*np.cos(e)-u[2]*np.sin(e),u[1]*np.sin(e)+u[2]*np.cos(e); dec=np.degrees(np.arcsin(z))+rng.normal(0,.05/3600)
            ra=np.degrees(np.arctan2(y,u[0]))+rng.normal(0,.05/3600)/np.cos(np.radians(dec)); 
            if p['ra'].min()>=0: ra%=360
            X['ra'].append(ra);X['dec'].append(dec);X['jd'].append(t);X['g'].append(int(round((21-Gm[a]-rng.normal(0,.08))*64)));X['tid'].append(int(h*1e9/204800)<<17);X['obj'].append(a)
    nx=len(X['ra']); print('injected',n,'detections',nx,round(time.time()-t0),'s',flush=True); jd=np.array(X['jd'])
    d={k:np.r_[p[k],np.array(X[k])] for k in ('ra','dec','jd')}; d['g']=np.r_[p['g'],np.clip(X['g'],0,500)].astype(np.int16); d['tid']=np.r_[p['tid'],np.array(X['tid'],np.int64)]; d['obs']=np.r_[p['obs'],G(jd)]; d['obj']=np.r_[-np.ones(len(p['ra']),int),X['obj']]
    o=np.argsort(d['jd']); d={k:v[o] for k,v in d.items()}; c,s,_,_=clean.run(d); d={k:v[~c&~s] for k,v in d.items()}
    if len(sys.argv)>11: np.savez(sys.argv[11],**d); json.dump([dict(r=x[0],G=float(m)) for x,m in zip(objs,Gm)],open(sys.argv[11]+'.json','w')); print('saved merged list')
    if len(sys.argv)>12: sys.exit()
    i,j=tracklets.build(d); F,A,B=both(d,i,j,pl); print('linked',len(F),round(time.time()-t0),'s',flush=True); R=[]
    def best(FF,a,ids):
        b=[(int((d['obj'][f[7]]==a).sum()),f) for f in FF if ok(f)]; b=[x for x in b if x[0]>=5 and x[0]>=.7*x[1][0]]; return max((x[0] for x in b),default=0)
    ids=None; sets=[[f for f in FF if ok(f) and (d['obj'][f[7]]>=0).any()] for FF in (F,A,B)]
    for a in range(n):
        own=d['jd'][d['obj']==a]; vis=1+int((np.diff(own)>3).sum()) if len(own) else 0
        R.append(dict(r=round(objs[a][0],2),G=round(float(Gm[a]),2),scans=int(scans[a]),inj=int(sum(x==a for x in X['obj'])),kept=len(own),visits=vis,found=best(sets[0],a,ids),pp=best(sets[1],a,ids),ps=best(sets[2],a,ids)))
    json.dump(R,open(out,'w')); 
    for lo,hi in ((18.5,19.5),(19.5,20),(20,20.3),(20.3,20.6),(20.6,20.9)):
        for rl,rh in ((5.5,10),(10,18),(18,30)):
            q=[z for z in R if lo<=z['G']<hi and rl<=z['r']<rh]; e=[z for z in q if z['visits']>=4 and z['kept']>=7]
            print(f"G {lo}-{hi} r {rl}-{rh}: n {len(q)} found {sum(z['found']>0 for z in q)} | with >=4 visits and >=7 detections {len(e)}: found {sum(z['found']>0 for z in e)}, pair+pair only {sum(z['pp']>0 for z in e)}, pair+single {sum(z['ps']>0 for z in e)}")

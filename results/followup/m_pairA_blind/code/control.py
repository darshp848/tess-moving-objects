# planted sources in raw pixels, whole chain again; run before the sets are measured
from ana import *
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(24); SP=setpos(); mean=SP.mean(1)
D={k:ld(k) for k in KS}
def draw(n,sep=10,lim=100):
    P=[]
    while len(P)<n:
        q=rng.uniform(-lim,lim,2)
        if np.hypot(*(mean-q).T).min()<8 or any(np.hypot(*(np.array(p)-q))<sep for p in P): continue
        P.append(q)
    return np.array(P)
def plant(paths,errs,sn,ext):
    A=[];B=[]
    for i,k in enumerate(KS):
        p=D[k]; ds=[]; g=np.isfinite(p['A']); sF=float(np.median(np.hypot(p['E'],p['Et'])[g]))*p['norm'][0]
        fl=sn*sF
        for I in p['sci']:
            raw=I.raw.copy(); K=np.pad(I.psf,10)
            if ext: K=gaussian_filter(K,3/2.3548/PX)
            r=K.shape[0]//2
            f=fl
            if ext:   # flux so that the aperture S/N is sn
                yy,xx=np.indices(K.shape)-r; frac=K[np.hypot(xx,yy)<=2.5/PX].sum(); gg=np.isfinite(p['B']); f=sn*I.sig*I.sc*np.sqrt(np.pi)*2.5/PX*1.1*p['norm'][1]/frac
            for (u,v),e in zip(paths,errs):
                x,y=I.bwd([u+e[0]],[v+e[1]])[0]; xi,yi=int(round(x)),int(round(y))
                if not(r<xi<2*H-r and r<yi<2*H-r): continue
                raw[yi-r:yi+r+1,xi-r:xi+r+1]+=ndshift(K,(y-yi,x-xi),order=3)*f/I.sc
            ds.append(I.sky(raw))
        a,b,_,_=snmaps(p['sci'],p['Ft'],p['Et'],p['Bt'],p['Ebt'],p['sm'],p['norm'],ds); A.append(a);B.append(b)
    return A,B
def run(paths,sn,ext):
    e=rng.uniform(-1.5,1.5,(len(paths),2)); A,B=plant(paths,e,sn,ext); return e,[(best(A,[p]*len(KS),True),best(B,[p]*len(KS),True)) for p in paths],A
def null(X,n,scr,seed):
    r=np.random.default_rng(seed); o=[]
    def one():
        while 1:
            q=r.uniform(-104,104,2)
            if np.hypot(*(mean-q).T).min()>=8: return q
    while len(o)<n:
        s=best(X,[one() for _ in KS] if scr else [one()]*len(KS))
        if np.isfinite(s): o.append(s)
    return np.array(o)
if __name__=='__main__':
    A0=[D[k]['A'] for k in KS]; B0=[D[k]['B'] for k in KS]; N={}
    for nm,X in(('A',A0),('B',B0)):
        for scr in(0,1): N[nm+'_'+('scrambled' if scr else 'moved')]=null(X,4000,scr,7+scr)
    np.savez('null.npz',**N)
    for q in N: print(q,len(N[q]),'median %.2f 99%% %.2f 99.9%% %.2f max %.2f'%(np.median(N[q]),*np.quantile(N[q],[.99,.999]),N[q].max()),flush=True)
    from ana import DISC,patch
    r=np.random.default_rng(99); T_=[]
    while len(T_)<4000:
        uv=[]
        while len(uv)<len(KS):
            q=r.uniform(-104,104,2)
            if np.hypot(*(mean-q).T).min()>=8: uv.append(q)
        p=np.where(DISC,patch(A0,uv),-np.inf); p=np.where(np.isnan(p),-np.inf,p).max((1,2)); g=np.isfinite(p)
        if g.sum()>=8: T_.append(np.clip(p[g],-2,6).sum()/np.sqrt(g.sum()))
    N['A_freepeak']=np.array(T_); np.savez('null.npz',**N); print('free-peak background median %.2f 99.9%% %.2f max %.2f'%(np.median(T_),np.quantile(T_,.999),max(T_)),flush=True)
    th={x:max(np.quantile(N[x+'_moved'],.999),np.quantile(N[x+'_scrambled'],.999)) for x in 'AB'}; print('thresholds (rule a)',th,flush=True)
    out=dict(thr=th)
    P=draw(1); e,r,_=run(P,6,False)
    for p,ee,(a,b) in zip(P,e,r): print('CONTROL path E %.1f N %.1f planted error %.2f %.2f -> A %.2f at %.2f %.2f, n %d, >=2: %d, S/N %s | B %.2f'%(*p,*ee,*a[:5],np.round(a[5],1).tolist(),b[0]),'PASS' if a[0]>th['A'] and a[4]*2>=a[3] else 'no',flush=True)
    out['control']=[dict(offset=p.tolist(),err=ee.tolist(),A=a[0],at=a[1:3],n=a[3],n2=a[4],sn=np.round(a[5],2).tolist(),B=b[0]) for p,ee,(a,b) in zip(P,e,r)]
    for ext in(False,):
        for sn in(3,4):
            P=draw(30); e,r,_=run(P,sn,ext); pa=np.array([np.nan_to_num(a[0])>th['A'] and a[4]*2>=a[3] for a,b in r]); pb=np.array([np.nan_to_num(b[0])>th['B'] and b[4]*2>=b[3] for a,b in r]); off=np.array([np.hypot(a[1]-q[0],a[2]-q[1]) for (a,b),q in zip(r,e)])
            print('planted','spread' if ext else 'point','S/N',sn,'found A %d B %d either %d of 30; median place error %.2f'%(pa.sum(),pb.sum(),(pa|pb).sum(),np.nanmedian(off)),flush=True); out[f'{"spread" if ext else "point"}{sn}']=[int(pa.sum()),int(pb.sum()),int((pa|pb).sum())]
    json.dump(out,open('control.json','w'),default=float)

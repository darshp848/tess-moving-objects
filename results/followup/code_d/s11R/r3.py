"""Rule 3 on the exposures at hand. r3.py inject | control | look      'look' prints the target; the others never do."""
import sys; from q import *
from scipy.optimize import least_squares
REF=['c4d_140329_043336','c4d_140718_035012','c4d_150607_035616','c4d_170215_070142','c4d_170215_074527']
WF={'r':21.65,'z':21.35}        # expected magnitude for V 22, V-r 0.35, r-z 0.3
I=load(); R=[Im(r) for r in REF]; h,S=pickle.load(open(D0/'orbit.pkl','rb')); C=f.Cloud(S,20000,-15,3,h=1.); MID=[C.middle(m.t,'decam')[:2] for m in I]; E0,N0=f.offsets(C.at(I[0].t,'decam'),*MID[0])
k=(E0-E0.mean())**2+(N0-N0.mean())**2; keep=k<np.percentile(k,99.5); g=np.arange(-20,20.1,.25); gx,gy=np.meshgrid(g,g); from scipy.spatial import cKDTree; ins=cKDTree(np.c_[E0[keep],N0[keep]]).query(np.c_[gx.ravel(),gy.ravel()])[0]<.6; GE,GN=gx.ravel()[ins],gy.ravel()[ins]
print('images',[(m.ref,m.filt,round(m.depth,2)) for m in I],'reference FWHM "',[round(m.fw*PX,2) for m in R],'grid points',len(GE),'area arcsec2',round(len(GE)/16),flush=True)
DR=[(a,b) for a in (-.5,-.25,0,.25,.5) for b in (-.5,-.25,0,.25,.5) if a*a+b*b<=.26]
W=np.array([10**(-.4*(WF[m.filt]-m.depth))*5 for m in I]); print('expected S/N for V 22',W.round(1))
def sky(i,e,n,sh=(0.,0.)): ra,de=MID[i]; c=np.cos(np.radians(de)); return ra+(e+sh[0])/3600/c,de+(n+sh[1])/3600
def width(m,ra,de):
    x,y=map(float,m.w.all_world2pix(ra,de,0)); X,Y=int(round(x)),int(round(y)); r=9
    if not(r<X<m.a.shape[1]-r-1 and r<Y<m.a.shape[0]-r-1): return (np.nan,np.nan)
    c=m.a[Y-r:Y+r+1,X-r:X+r+1]; ok=~m.bad[Y-r:Y+r+1,X-r:X+r+1]; yy,xx=np.mgrid[Y-r:Y+r+1,X-r:X+r+1]
    def fn(p): return ((p[0]*np.exp(-(xx-p[1])**2/2/p[3]**2-(yy-p[2])**2/2/p[4]**2)+p[5]-c)[ok])
    try: q=least_squares(fn,[np.nanmax(c),x,y,m.s,m.s,0.]).x
    except Exception: return (np.nan,np.nan)
    return abs(q[3])/m.s,abs(q[4])/m.s
def search(IM,sh=(0.,0.)):
    """Best offset of the moved region that passes every part of the rule, or the best failing one with the reason."""
    A=[]
    for i,m in enumerate(IM): A.append(np.nanmax([np.nan_to_num(m.sample(*sky(i,GE+a,GN+b,sh)),nan=-9.) for a,b in DR],0))
    A=np.array(A); J=np.where((A>-8).all(0),(W[:,None]*A).sum(0)/np.sqrt((W**2).sum()),-9.); out=[]
    use=J.copy()
    for _ in range(12):
        j=int(use.argmax())
        if use[j]<6: break
        d=(GE-GE[j])**2+(GN-GN[j])**2<2.; use[d]=-9
        ii=np.where(d)[0]; j=ii[J[ii].argmax()]; P=[]; ok=True; why=[]; st=[]
        for i,m in enumerate(IM):
            q=max(DR,key=lambda o:np.nan_to_num(m.sample(*sky(i,np.array([GE[j]+o[0]]),np.array([GN[j]+o[1]]),sh)),nan=-9.)[0]); ra,de=sky(i,GE[j]+q[0],GN[j]+q[1],sh); s=float(m.sample(np.array([ra]),np.array([de]))[0]); P.append((ra,de,s,m.zp-2.5*np.log10(max(s,1e-3)*float(m.sample(np.array([ra]),np.array([de]),m.sd)[0])/m.ap)))
        for i,p in enumerate(P):
            o=[]
            for k_,m in enumerate(IM):
                if k_!=i and np.hypot((P[k_][0]-p[0])*np.cos(np.radians(p[1])),P[k_][1]-p[1])*3600>3: o.append(float(m.sample(np.array([p[0]]),np.array([p[1]]))[0]))
            for m in R: o.append(float(m.sample(np.array([p[0]]),np.array([p[1]]))[0]))
            st.append([round(v,1) for v in o])
            if np.nanmax(np.r_[o,-9])>=3.5: ok=False; why.append(f'fixed source at place {i}')
            if np.isfinite(o).sum()<2: ok=False; why.append(f'no check at place {i}')
        lim=[4. if m.filt=='r' else -9 for m in IM]
        if sum(m.filt=='r' for m in IM)<2: lim=[4.]*len(IM)
        if any(p[2]<l for p,l in zip(P,lim)): ok=False; why.append('S/N of one image')
        wd=[width(m,p[0],p[1]) for m,p in zip(IM,P)]
        if ok and any(not(.65<v<1.35) for m,w_ in zip(IM,wd) if m.filt=='r' for v in w_): ok=False; why.append('width')
        if ok:
            fl=np.array([10**(-.4*p[3]) for p in P]); er=fl/np.array([p[2] for p in P]); rr=[i for i,m in enumerate(IM) if m.filt=='r']; zz=[i for i,m in enumerate(IM) if m.filt=='z']
            for a in (rr,zz):
                if len(a)==2 and abs(fl[a[0]]-fl[a[1]])>3*np.hypot(*er[a]): ok=False; why.append('flux')
            if rr and zz:
                fr,ez=fl[rr].mean(),fl[zz].mean(); hi,lo=fr*10**(.4*1.2),fr*10**(-.4*.2); e3=3*np.hypot(er[zz].max(),er[rr].max())
                if ez>hi+e3 or ez<lo-e3: ok=False; why.append('colour')
        out.append(dict(ok=ok,J=round(float(J[j]),1),off=(round(float(GE[j]),2),round(float(GN[j]),2)),P=[tuple(round(float(v),6 if q<2 else 2) for q,v in enumerate(p)) for p in P],other=st,width=[tuple(round(float(v),2) for v in w_) for w_ in wd],why=why))
        if ok: break
    return out
def places(n,seed,rmin=45):
    rng=np.random.default_rng(seed); L=[]
    while len(L)<n:
        s=(rng.uniform(-240,240),rng.uniform(-240,240))
        if np.hypot(*s)<rmin: continue
        if all((lambda x,y:60<x<m.a.shape[1]-60 and 60<y<m.a.shape[0]-60)(*map(float,m.w.all_world2pix(*sky(i,0,0,s),0))) for i,m in enumerate(I)) and sum((lambda x,y:60<x<m.a.shape[1]-60 and 60<y<m.a.shape[0]-60)(*map(float,m.w.all_world2pix(*sky(1,0,0,s),0))) for m in R)>=3: L.append(s)
    return L
if __name__=='__main__':
    m_=sys.argv[1]
    if m_=='inject':
        rng=np.random.default_rng(2)
        for V in (21.5,22.,22.3,22.6,23.):
            L=places(80,11); t=rng.integers(len(E0),size=len(L)); IM=[]
            for i,m in enumerate(I):
                Ei,Ni=f.offsets(C.at(m.t,'decam')[:,t],*MID[i]); xy=[m.w.all_world2pix(*sky(i,e,n,s),0) for e,n,s in zip(Ei,Ni,L)]; K=Im(m.ref,add=[(float(x),float(y),V-22+WF[m.filt]) for x,y in xy],width=m.fw); IM.append(K)
            ok=0; why={}
            for q,s in enumerate(L):
                r=search(IM,s); good=[x for x in r if x['ok'] and np.hypot(x['off'][0]-E0[t[q]],x['off'][1]-N0[t[q]])<1.]; ok+=bool(good)
                if not good: 
                    for x in r:
                        if np.hypot(x['off'][0]-E0[t[q]],x['off'][1]-N0[t[q]])<1.2: 
                            for y in x['why']: why[y]=why.get(y,0)+1
            print('V',V,'found',ok,'of',len(L),'reasons of the missed',why,flush=True)
    if m_=='control':
        L=places(200,5); n=0
        for s in L:
            r=[x for x in search(I,s) if x['ok']]; n+=bool(r)
            if r: print('  passes at shift',np.round(s,1),r[0],flush=True)
        print('shifted places that pass',n,'of',len(L))
    if m_=='look':
        r=search(I)
        for x in r: print(x)
        print('TARGET passes' if any(x['ok'] for x in r) else 'TARGET: nothing passes')
        if not r: print('best joint S/N below 6')
        x=[float(np.mean([np.isfinite(m.sample(*sky(i,GE,GN))).mean()])) for i,m in enumerate(I)]; print('usable share of the region per image',np.round(x,2))

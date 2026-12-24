"""Rule 3 with the net S/N (older images of the same filter subtracted). r3b.py inject | control | look"""
import sys; from q import *
from scipy.optimize import least_squares; from scipy.spatial import cKDTree
REF=dict(r=['c4d_140329_043336','c4d_140718_035012','c4d_150607_035616'],z=['c4d_170215_070142','c4d_170215_074527']); WF={'r':21.65,'z':21.35}
IMS=EXP[1:3]; I=[Im(r) for r in IMS]; h,S=pickle.load(open(D0/'orbit.pkl','rb')); C=f.Cloud(S,20000,-15,3,h=1.); MID=[C.middle(m.t,'decam')[:2] for m in I]; E0,N0=f.offsets(C.at(I[0].t,'decam'),*MID[0])
k=(E0-E0.mean())**2+(N0-N0.mean())**2; keep=k<np.percentile(k,99.5); g=np.arange(-20,20.1,.25); gx,gy=np.meshgrid(g,g); ins=cKDTree(np.c_[E0[keep],N0[keep]]).query(np.c_[gx.ravel(),gy.ravel()])[0]<.6; GE,GN=gx.ravel()[ins],gy.ravel()[ins]
def back(m):
    """Highest fixed flux at each pixel of m from the older images, and its error, in counts of m."""
    H,W=m.a.shape; st=20; yy,xx=np.mgrid[0:H+st:st,0:W+st:st]; ra,de=m.w.all_pix2world(xx.ravel(),yy.ravel(),0); F=[]; e=[]; q=m.sn; pk=np.argwhere((q==maximum_filter(q,15))&(q>40)&(q<600)); pk=pk[(pk[:,0]>20)&(pk[:,0]<H-20)&(pk[:,1]>20)&(pk[:,1]<W-20)]; fm=(m.sn*m.sd/m.ap)[pk[:,0],pk[:,1]]
    Y,X=np.indices((H,W),dtype=np.float32)
    for r in REF[m.filt]:
        R=Im(r); u,v=R.w.all_world2pix(ra,de,0,quiet=True); U=map_coordinates(u.reshape(yy.shape),[Y/st,X/st],order=1,mode='nearest'); V=map_coordinates(v.reshape(yy.shape),[Y/st,X/st],order=1,mode='nearest'); G=map_coordinates((R.sn*R.sd/R.ap).astype(np.float32),[V,U],order=1,cval=np.nan); B=map_coordinates((R.sn<-50).astype(np.float32),[V,U],order=1,cval=1.)>0; sd=map_coordinates((R.sd/R.ap).astype(np.float32),[V,U],order=1,cval=np.nan); G=np.where(B,np.nan,G)
        t=fm/G[pk[:,0],pk[:,1]]; t=t[np.isfinite(t)&(t>0)]; sc=np.median(t); F.append(G*sc); e.append(sd*sc); print('  older image',r,'scale',round(float(sc),4),'scatter',round(float(1.48*np.median(np.abs(t/sc-1))),3),'stars',len(t),'depth',round(m.zp-2.5*np.log10(5*np.nanmedian(sd)*sc),2),'cover',round(float(np.isfinite(G).mean()),2),flush=True)
    F,e=np.array(F),np.array(e); n=np.isfinite(F).sum(0); j=np.nanargmax(np.where(np.isfinite(F),F,-1e30),0); b=np.take_along_axis(F,j[None],0)[0]; s=np.take_along_axis(e,j[None],0)[0]; return np.where(n>0,b,np.nan).astype(np.float32),s.astype(np.float32)
print('images',[(m.ref,m.filt,round(m.depth,2)) for m in I],'grid points',len(GE),flush=True); BK=[back(m) for m in I]
W=np.array([10**(-.4*(WF[m.filt]-m.depth))*5 for m in I]); print('expected S/N for V 22',W.round(1),flush=True)
def net(m,B):
    F=np.where(m.sn<-50,np.nan,m.sn*m.sd/m.ap); b=np.maximum(B[0],0); s=np.sqrt((m.sd/m.ap)**2+B[1]**2+(.15*b)**2); v=(F-b)/s; v=np.where(b<.5*F,v,np.minimum(v,3.9)); m.net=np.nan_to_num(v,nan=-99.); m.nf=np.nan_to_num(F-b); m.ns=np.nan_to_num(s,nan=1e9); return m
for m,b in zip(I,BK): net(m,b)
DR=[(a,b) for a in (-.5,-.25,0,.25,.5) for b in (-.5,-.25,0,.25,.5) if a*a+b*b<=.26]
def sky(i,e,n,sh=(0.,0.)): ra,de=MID[i]; c=np.cos(np.radians(de)); return ra+(e+sh[0])/3600/c,de+(n+sh[1])/3600
def width(m,ra,de):
    x,y=map(float,m.w.all_world2pix(ra,de,0)); X,Y=int(round(x)),int(round(y)); r=9
    if not(r<X<m.a.shape[1]-r-1 and r<Y<m.a.shape[0]-r-1): return (np.nan,np.nan)
    c=m.a[Y-r:Y+r+1,X-r:X+r+1]; ok=~m.bad[Y-r:Y+r+1,X-r:X+r+1]; yy,xx=np.mgrid[Y-r:Y+r+1,X-r:X+r+1]; ok&=np.hypot(xx-x,yy-y)<2.2*m.fw
    def fn(p): return ((p[0]*np.exp(-(xx-p[1])**2/2/p[3]**2-(yy-p[2])**2/2/p[4]**2)+p[5]-c)[ok])
    try: q=least_squares(fn,[np.nanmax(c),x,y,m.s,m.s,0.]).x
    except Exception: return (np.nan,np.nan)
    return abs(q[3])/m.s,abs(q[4])/m.s
def search(IM,sh=(0.,0.)):
    A=np.array([[m.sample(*sky(i,GE+a,GN+b,sh),m.net) for a,b in DR] for i,m in enumerate(IM)]); A=np.nan_to_num(A,nan=-99.); best=A.argmax(1); M=A.max(1); J=(W[:,None]*M).sum(0)/np.sqrt((W**2).sum()); use=np.where((M>=4).all(0)&(J>=6),J,-9); out=[]
    while use.max()>0:
        j=int(use.argmax()); use[(GE-GE[j])**2+(GN-GN[j])**2<1.]=-9; P=[]; why=[]
        for i,m in enumerate(IM):
            o=DR[best[i,j]]; ra,de=[np.array([v]) for v in sky(i,GE[j]+o[0],GN[j]+o[1],sh)]; fl=float(m.sample(ra,de,m.nf)[0]); er=float(m.sample(ra,de,m.ns)[0]); P.append(dict(ra=round(float(ra[0]),6),dec=round(float(de[0]),6),sn=round(float(M[i,j]),1),raw_sn=round(float(m.sample(ra,de)[0]),1),mag=round(m.zp-2.5*np.log10(max(fl,1e-3)),2),err=round(1.086*er/max(fl,1e-3),2),width=[round(float(v),2) for v in width(m,float(ra[0]),float(de[0]))]))
        for m,p in zip(IM,P):
            if m.filt=='r' and not all(.65<v<1.35 for v in p['width']): why.append('width')
        rz=P[0]['mag']-P[1]['mag']; er=3*np.hypot(P[0]['err'],P[1]['err'])
        if not -.2-er<rz<1.2+er: why.append('colour')
        out.append(dict(ok=not why,J=round(float(J[j]),1),off=(round(float(GE[j]),2),round(float(GN[j]),2)),P=P,why=why))
    return out
def places(n,seed,rmin=45):
    rng=np.random.default_rng(seed); L=[]
    while len(L)<n:
        s=(rng.uniform(-240,240),rng.uniform(-240,240))
        if np.hypot(*s)<rmin: continue
        if all((lambda x,y:60<x<m.a.shape[1]-60 and 60<y<m.a.shape[0]-60)(*map(float,m.w.all_world2pix(*sky(i,0,0,s),0))) for i,m in enumerate(I)) and all((m.sample(*sky(i,GE[::40],GN[::40],s),np.isfinite(b[0]).astype(np.float32))>.9).mean()>.7 for i,(m,b) in enumerate(zip(I,BK))): L.append(s)
    return L
if __name__=='__main__':
    m_=sys.argv[1]
    if m_=='inject':
        rng=np.random.default_rng(2)
        for V in (21.5,22.,22.3,22.6,23.,23.3):
            L=places(100,11); t=rng.integers(len(E0),size=len(L)); IM=[]
            for i,m in enumerate(I):
                Ei,Ni=f.offsets(C.at(m.t,'decam')[:,t],*MID[i]); IM.append(net(Im(m.ref,add=[(float(x),float(y),V-22+WF[m.filt]) for x,y in (m.w.all_world2pix(*sky(i,e,n,s),0) for e,n,s in zip(Ei,Ni,L))],width=m.fw),BK[i]))
            ok=0; cov=0; why={}
            for q,s in enumerate(L):
                r=search(IM,s); near=[x for x in r if np.hypot(x['off'][0]-E0[t[q]],x['off'][1]-N0[t[q]])<1.]; good=any(x['ok'] for x in near); ok+=good; w='' if good else 'not detected in both' if not near else '/'.join(near[0]['why'])
                if w: why[w]=why.get(w,0)+1
            print('V',V,'found',ok,'of',len(L),'missed because',why,flush=True)
    if m_=='control':
        L=places(200,5); n=0
        for s in L:
            r=[x for x in search(I,s) if x['ok']]; n+=bool(r)
            if r: print('  passes at shift',np.round(s,1),r[0],flush=True)
        print('shifted places that pass',n,'of',len(L))
    if m_=='look':
        r=search(I); [print(x) for x in r]; print('TARGET passes' if any(x['ok'] for x in r) else 'TARGET: nothing passes'); print('usable share of the region per image',[round(float((m.sample(*sky(i,GE,GN),m.net)>-50).mean()),2) for i,m in enumerate(I)])

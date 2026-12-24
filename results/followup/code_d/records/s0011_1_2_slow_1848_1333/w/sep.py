"""Lone sources in image i1 (8 September 2019 i, CCD N29), depth, and links with the leads of image f."""
from img import *; import gc
C,S=cloud(40000,-120,160,h=4.); CC=json.load(open(D+'centres.json')); t=CC['c4d_190908_001759'][2]+45/86400; ra,de=227.6,-39.88; OE,ON=f.offsets(C.at(t,'decam'),ra,de); OT=cKDTree(np.c_[OE,ON]); dd=OT.query(np.c_[OE,ON],k=2)[0][:,1]
R=[]
for n,b in [('decam-1110495-S7','g'),('decam-1110498-N8','g'),('decam-1110498-N9','g'),('decam-1110500-S7','g'),('decam-1197216-S27','r'),('decam-1197216-S28','r'),('decam-1304214-N10','g'),('decam-1304214-N11','g'),('decam-417607-S10','r'),('decam-417607-S11','r'),('decam-417608-S10','r'),('decam-417608-S11','r'),('decam-620922-N12','z'),('decam-620922-N13','z'),('decam-823992-N12','g'),('decam-823992-N13','g')]:
    try:
        q=Im(n,ra,de,57800.,'sep',5000,band=b); print(q.info(),'depth',np.percentile(q.mag(5*q.err[q.good]),[10,50,90]).round(2),flush=True); q.sn=q.sn.astype('f4')
        for a in ('d','w','fl','err','n','E','N','sky','good','m'): q.__dict__.pop(a,None)
        gc.collect(); R.append(q)
    except Exception as e: print(n,'failed',repr(e)[:150],flush=True)
def veto(E,N):
    V=np.array([q.at(E,N) for q in R]).reshape(len(R),-1); nt=np.array([q.name.split('-')[1] for q in R]); G=np.array([np.nanmax(np.where(np.isfinite(V[nt==u]),V[nt==u],-99),0) for u in np.unique(nt)]); return (G>-99).sum(0),G.max(0),G
M=Im('c4d_190908_001759_%s_60',ra,de,t,'sep',5000,band='i'); W=M.sn.shape; print(M.info(),'depth',np.percentile(M.mag(5*M.err[M.good]),[10,50,90]).round(2)); X,Y=M.xy(OE,ON); on=(X>8)&(X<W[1]-8)&(Y>8)&(Y<W[0]-8); print('share of the orbits on it',on.mean().round(3)); P=M.peaks(5.); br=(P['sn']>8)&(P['mag']>17); lo,hi=np.percentile(P['sharp'][br],[2.5,97.5]); n,mx,V=veto(P['E'],P['N']); wd=2.4/P['sn']; star=(P['sharp']>lo-wd)&(P['sharp']<hi+wd); lone=(n>=3)&(mx<3.5)&star&(P['mag']>20.3)&(P['mag']<23.)
print('sources',len(n),'enough nights',(n>=3).mean().round(3),'lone star-like',lone.sum()); o=np.where(on)[0]; rng=np.random.default_rng(3)
for mag in (21.,21.4,21.8,22.,22.2,22.4,22.6):
    w={}
    for z in rng.choice(o,120):
        x,y=[float(v) for v in M.xy(OE[z],ON[z])]; X,Y=int(round(x)),int(round(y)); H=22
        if not(H<X<W[1]-H and H<Y<W[0]-H): continue
        sl=np.s_[Y-H:Y+H+1,X-H:X+H+1]; yy,xx=np.mgrid[sl]; G=10**(.4*(M.zp-M.dm-mag))*np.exp(-((xx-x)**2+(yy-y)**2)/2/M.sig**2)/2/np.pi/M.sig**2; d_=np.where(M.bad[sl],0,M.d[sl]+G); a=fftconvolve(d_*M.w[sl],M.k,'same'); b=np.maximum(fftconvolve(M.w[sl],M.k**2,'same'),1e-12*M.w.max()); sn=np.where(M.good[sl],a/np.sqrt(b)/M.n[sl],0); j,i=np.unravel_index(np.where(np.hypot(xx-x,yy-y)<2.5,sn,-9).argmax(),sn.shape); v=sn[j,i]; fl=a[j,i]/b[j,i]; sh=d_[j-1:j+2,i-1:i+2].sum()/max(fl*M.k[9:12,9:12].sum(),1e-9); u=veto(np.array([OE[z]]),np.array([ON[z]]))
        r='not detected' if v<5 or sn[j-2:j+3,i-2:i+3].max()>v else 'shape' if not(lo-2.4/v<sh<hi+2.4/v) else 'too few nights' if u[0][0]<3 else 'fixed source' if u[1][0]>=3.5 else 'ok'; w[r]=w.get(r,0)+1
    print('injected i',mag,'found',round(w.get('ok',0)/sum(w.values()),2),w,flush=True)
L=[dict(ra=ra+P['E'][i]/3600/M.c,de=de+P['N'][i]/3600,E=float(P['E'][i]),N=float(P['N'][i]),sn=float(P['sn'][i]),mag=float(P['mag'][i]),sharp=float(P['sharp'][i]),code=int(P['code'][i]),other=V[:,i].round(1).tolist()) for i in np.where(lone)[0]]; json.dump(L,open(D+'sep_lone.json','w'))

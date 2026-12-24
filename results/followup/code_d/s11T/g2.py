"""Rule 3b: lone sources in g2 (5 June 2019).  g2.py: controls, depth, injections.  g2.py target: the target."""
from img import *
C,S=cloud(8000,-60,60,h=2.); t=58639.25101925+45/86400; ra,de,L,_=C.middle(t,'decam'); OE,ON=f.offsets(C.at(t,'decam'),ra,de); OT=cKDTree(np.c_[OE,ON]); print('centre',ra,de)
M=Im('c4d_190605_060128_%s_44',ra,de,t,'june',900,band='g'); print(M.info(),flush=True)
K=[('c4d_190216_081655_%s_21','g'),('c4d_170531_022326_%s_21','g'),('c4d_170601_012256_%s_21','i'),('decam-620923-S10','z'),('decam-417607-N27','r'),('decam-1197216-N13','r'),('decam-1110499-S17','g'),('decam-1110504-S17','g'),('decam-1200709-S17','z'),('decam-1210917-S17','z')]
R=[]
for n,b in K:
    try: q=Im(n,ra,de,57800.,'june',900,band=b); R.append(q); print(q.info(),'depth 10/50/90',q.depth(0,0,60),flush=True)
    except Exception as e: print(n,'failed',repr(e)[:200],flush=True)
r_=np.hypot(M.E,M.N); print('g2 depth within 60":',M.depth(0,0,60),'mask codes there',np.unique(M.m[r_<60],return_counts=True))
near=np.zeros(M.sn.shape,bool); d,_=OT.query(np.c_[M.E.ravel(),M.N.ravel()],distance_upper_bound=1.5); near=np.isfinite(d).reshape(M.sn.shape); print('region area sq arcsec',near.sum()*.262**2,'share of the area masked',M.bad[near].mean().round(3),'depth in region',np.percentile(M.mag(5*M.err[near]),[10,50,90]).round(2))
def veto(E,N):
    V=np.array([q.at(E,N) for q in R]).reshape(len(R),-1); n=np.isfinite(V).sum(0); return n,np.nanmax(np.where(np.isfinite(V),V,-99),0),V
P=M.peaks(5.); st=np.array([M.sn.shape]); s0=P['sn']; bright=(P['sn']>8)&(P['mag']>18); lo,hi=np.percentile(P['sharp'][bright],[2.5,97.5]); print('sharpness of sources S/N>8',lo.round(2),hi.round(2))
n,mx,V=veto(P['E'],P['N']); wd=1.2/P['sn']*2; star=(P['sharp']>lo-wd)&(P['sharp']<hi+wd); lone=(n>=3)&(mx<3.5)&star&(P['mag']>21.6)&(P['mag']<23.4); print('sources',len(n),'lone and star-like in range',lone.sum(),'lone any mag',((n>=3)&(mx<3.5)).sum(),'enough comparison images',(n>=3).mean().round(3))
def hits(ox,oy): d,_=OT.query(np.c_[P['E']-ox,P['N']-oy]); return np.where(lone&(d<1.5))[0]
rng=np.random.default_rng(1); c=[]; W=M.sn.shape
while len(c)<400:
    o=rng.uniform(-230,230,2)
    if np.hypot(*o)<100: continue
    X,Y=M.xy(OE[:200]+o[0],ON[:200]+o[1])
    if ((X<8)|(Y<8)|(X>W[1]-8)|(Y>W[0]-8)).mean()>.05: continue
    c.append(len(hits(*o)))
c=np.array(c); print('moved regions that hold a lead',(c>0).sum(),'of 400',flush=True)
if 'target' not in sys.argv or 'inject' in sys.argv:
  for mag in (21.8,22.2,22.6,22.8,23.,23.2,23.4,23.6):
    ok=m=0; why={}
    for k in rng.choice(len(OE),150):
        x,y=[float(v) for v in M.xy(OE[k],ON[k])]; m+=1; X,Y=int(round(x)),int(round(y)); H=45
        if not(H<X<W[1]-H and H<Y<W[0]-H): why['edge']=why.get('edge',0)+1; continue
        sl=np.s_[Y-H:Y+H+1,X-H:X+H+1]; yy,xx=np.mgrid[sl]; G=10**(.4*(M.zp-M.dm-mag))*np.exp(-((xx-x)**2+(yy-y)**2)/2/M.sig**2)/2/np.pi/M.sig**2; dd=np.where(M.bad[sl],0,M.d[sl]+G); a=fftconvolve(dd*M.w[sl],M.k,'same'); b=np.maximum(fftconvolve(M.w[sl],M.k**2,'same'),1e-12*M.w.max()); sn=np.where(M.good[sl],a/np.sqrt(b)/M.n[sl],0); j,i=np.unravel_index(np.where(np.hypot(xx-x,yy-y)<2.5,sn,-9).argmax(),sn.shape); v=sn[j,i]
        z=sn[max(j-2,0):j+3,i-2:i+3].max(); fl=a[j,i]/b[j,i]; sh=dd[j-1:j+2,i-1:i+2].sum()/max(fl*M.k[9:12,9:12].sum(),1e-9); mg=float(M.mag(fl)); e,n_=OE[k],ON[k]; q=veto(np.array([e]),np.array([n_])); w='not detected' if v<5 or z>v else 'blend shape' if not(lo-2.4/v<sh<hi+2.4/v) else 'magnitude' if not 21.4<mg<23.6 else 'fixed source or too few images' if q[0][0]<3 or q[1][0]>=3.5 else 'ok'; why[w]=why.get(w,0)+1
    print('injected g',mag,why,flush=True)
if 'target' in sys.argv:
    h=hits(0,0); d,_=OT.query(np.c_[P['E'],P['N']]); print('TARGET leads',len(h))
    for k in np.where(d<1.5)[0]:
        if mx[k]<5 or k in h: print('LEAD' if k in h else '    ','E %.2f N %.2f S/N %.1f g %.2f sharp %.2f code %d orbit dist %.1f'%(P['E'][k],P['N'][k],P['sn'][k],P['mag'][k],P['sharp'][k],P['code'][k],d[k]),'RA Dec %.6f %.6f'%(ra+P['E'][k]/3600/M.c,de+P['N'][k]/3600),'other nights',n[k],V[:,k].round(1))
    print('sources in the region',(d<1.5).sum())

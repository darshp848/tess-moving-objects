"""Rule 4: lone sources in image f (16 February 2019 g).  f4.py: controls, depth.  f4.py target: writes leads"""
from img import *; import gc
TG='target' in sys.argv; C,S=cloud(40000,-120,60,h=4.); t=58530.35605+45/86400
C1=json.load(open(D+'centres.json'))['c4d_190216_083251']; t=C1[2]+C1[3]/2/86400; ra,de=230.47977,-40.49249; OE,ON=f.offsets(C.at(t,'decam'),ra,de); OT=cKDTree(np.c_[OE,ON]); dd=OT.query(np.c_[OE,ON],k=2)[0][:,1]; print('orbit spacing " 50/90/99%',np.percentile(dd,[50,90,99]).round(1))
def slim(q):
    q.sn=q.sn.astype('f4')
    for a in ('d','w','fl','err','n','E','N','sky','good','m'): q.__dict__.pop(a,None)
    gc.collect(); return q
OTH=[('decam-417595-S28','r'),('decam-417595-S24','r'),('decam-417595-S23','r'),('decam-417596-S28','r'),('decam-417596-S24','r'),('decam-417596-S23','r'),('decam-620928-S3','z'),('decam-620928-S4','z'),('decam-620928-S10','z'),('decam-620928-S11','z'),('decam-620928-N4','z'),('decam-1110894-S17','g'),('decam-1110894-S11','g'),('decam-1110894-S18','g'),('decam-651348-S4','g'),('decam-651348-S11','g'),('decam-651348-N4','g'),('decam-651348-S10','g'),('decam-651348-S3','g'),('decam-331552-N14','r'),('decam-331552-N8','r'),('decam-331662-N14','r'),('decam-331662-N8','r'),('decam-332445-N8','r'),('decam-332445-N14','r')]
CF=D+'cmp_feb.pkl'; R=pickle.load(open(CF,'rb')) if os.path.exists(CF) else []
for n,b in ([] if R else OTH):
    try: q=Im(n,ra,de,57800.,'feb',5000,band=b); print(q.info(),'depth',np.percentile(q.mag(5*q.err[q.good]),[10,50,90]).round(2),flush=True); R.append(slim(q))
    except Exception as e: print(n,'failed',repr(e)[:150],flush=True)
if not os.path.exists(CF): pickle.dump(R,open(CF,'wb'))
DEP={}
for l in open(D+'w/f4b.log'):
    m=re.match(r'(decam\S+) .*depth \[ ?([\d.]+) +([\d.]+)',l)
    if m: DEP[m[1]]=float(m[3])
LM=dict(r=.1,z=.3,g=-.75)
def veto(E,N,mg):
    V=np.array([(lambda v:np.where(np.isfinite(v)&(v>=3.5)&(mg-(DEP[q.name]-2.5*np.log10(np.maximum(v,.1)/5))<=LM[q.band]),3.4,v))(q.at(E,N)) for q in R]).reshape(len(R),-1); nt=np.array([q.name.split('-')[1] for q in R]); G=np.array([np.nanmax(np.where(np.isfinite(V[nt==u]),V[nt==u],-99),0) for u in np.unique(nt)]); return (G>-99).sum(0),G.max(0),G
LD=[]; NL=[]; rng=np.random.default_rng(1); SH=[]
while len(SH)<200:
    a,b=rng.uniform(-480,480,2)
    if np.hypot(a,b)>60: SH.append((a,b))
ctl=np.zeros(200); cov=np.zeros(200); tot=0; INJ={}
for k in (28,21,35):
    M=Im('c4d_190216_083251_%s_'+str(k),ra,de,t,'feb',5000,band='g'); print(M.info(),'depth',np.percentile(M.mag(5*M.err[M.good]),[10,50,90]).round(2),flush=True); W=M.sn.shape
    P=M.peaks(5.); br=(P['sn']>8)&(P['mag']>18); lo,hi=np.percentile(P['sharp'][br],[2.5,97.5]); n,mx,V=veto(P['E'],P['N'],P['mag']); wd=2.4/P['sn']; star=(P['sharp']>lo-wd)&(P['sharp']<hi+wd); rngm=(P['mag']>21.6)&(P['mag']<23.6); any_=(n>=3)&(mx<3.5); TA=cKDTree(np.c_[P['E'],P['N']][any_]) if any_.any() else None; crowd=np.array([len(v) for v in TA.query_ball_point(np.c_[P['E'],P['N']],45.)]); print('lone sources dropped for crowding',(any_&star&rngm&(crowd>4)).sum()); lone=any_&star&rngm&(crowd<=4); print('CCD',k,'sources',len(n),'enough other nights',(n>=3).mean().round(3),'lone any',((n>=3)&(mx<3.5)).sum(),'lone star-like in range',lone.sum(),'area arcmin2',round((~M.bad).sum()*.262**2/3600),'sharp',lo.round(2),hi.round(2),flush=True)
    lk=np.where(lone)[0]; q=np.c_[P['E'],P['N']][lk]
    X,Y=M.xy(OE,ON); on=(X>8)&(X<W[1]-8)&(Y>8)&(Y<W[0]-8); tot+=on.mean(); lim=lambda dn:np.where(dn>3,5.,1.5)
    for s,(a,b) in enumerate(SH):
        X,Y=M.xy(OE[:3000]+a,ON[:3000]+b); cov[s]+=((X>8)&(X<W[1]-8)&(Y>8)&(Y<W[0]-8)).mean()
        if len(q): dn,j=OT.query(q-np.array([a,b])); ctl[s]+=(dn<lim(dd[j])).sum()
    for i in lk: NL.append(dict(k=k,E=float(P['E'][i]),N=float(P['N'][i]),sn=float(P['sn'][i]),mag=float(P['mag'][i])))
    if TG and len(q):
        dn,j=OT.query(q)
        for i,dn_,j_ in zip(lk,dn,j):
            if dn_<lim(dd[j_]): LD.append(dict(k=k,ra=ra+P['E'][i]/3600/M.c,de=de+P['N'][i]/3600,sn=float(P['sn'][i]),mag=float(P['mag'][i]),sharp=float(P['sharp'][i]),code=int(P['code'][i]),other=V[:,i].round(1).tolist(),dist=float(dn_)))
    o=np.where(on)[0]
    for mag in (22.,22.4,22.8,23.2,23.4,23.6):
        w=INJ.setdefault(mag,{})
        for z in rng.choice(o,max(4,int(150*on.mean()/.86))):
            x,y=[float(v) for v in M.xy(OE[z],ON[z])]; X,Y=int(round(x)),int(round(y)); H=20
            if not(H<X<W[1]-H and H<Y<W[0]-H): continue
            sl=np.s_[Y-H:Y+H+1,X-H:X+H+1]; yy,xx=np.mgrid[sl]; G=10**(.4*(M.zp-M.dm-mag))*np.exp(-((xx-x)**2+(yy-y)**2)/2/M.sig**2)/2/np.pi/M.sig**2; d_=np.where(M.bad[sl],0,M.d[sl]+G); a=fftconvolve(d_*M.w[sl],M.k,'same'); b=np.maximum(fftconvolve(M.w[sl],M.k**2,'same'),1e-12*M.w.max()); sn=np.where(M.good[sl],a/np.sqrt(b)/M.n[sl],0); j,i=np.unravel_index(np.where(np.hypot(xx-x,yy-y)<2.,sn,-9).argmax(),sn.shape); v=sn[j,i]; fl=a[j,i]/b[j,i]; sh=d_[j-1:j+2,i-1:i+2].sum()/max(fl*M.k[9:12,9:12].sum(),1e-9); mg=float(M.mag(fl)); u=veto(np.array([OE[z]]),np.array([ON[z]]),mg)
            r='not detected' if v<5 or sn[j-2:j+3,i-2:i+3].max()>v else 'shape' if not(lo-2.4/v<sh<hi+2.4/v) else 'magnitude' if not 21.4<mg<23.8 else 'too few nights' if u[0][0]<3 else 'fixed source' if u[1][0]>=3.5 else 'crowd of lone sources' if len(TA.query_ball_point([OE[z],ON[z]],45.))>3 else 'ok'; w[r]=w.get(r,0)+1
    del M; gc.collect()
for m_,w in INJ.items(): n_=sum(w.values()); print('injected g',m_,'found',round(w.get('ok',0)/n_,2),w)
g=cov>.6; print('share of orbits on these CCDs',round(float(tot),3),'; moved regions with cover > 0.6:',g.sum(),'leads per region mean',ctl[g].mean().round(2),'max',ctl[g].max(),'share with none',(ctl[g]==0).mean().round(2),'per full cover',(ctl[g].sum()/cov[g].sum()*tot).round(2)); json.dump(NL,open(D+'f_lone_c.json','w'))
if TG:
    print('TARGET leads',len(LD)); json.dump(LD,open(D+'f_leads_c.json','w'))
    for l in sorted(LD,key=lambda l:-l['sn']): print(' CCD %d RA %.6f Dec %.6f S/N %.1f g %.2f sharp %.2f code %d orbit dist %.1f other'%tuple(l[k] for k in ('k','ra','de','sn','mag','sharp','code','dist')),l['other'])

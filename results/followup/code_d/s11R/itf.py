"""Rule 1: MPC isolated tracklets of 2012 to 2026 against the TESS orbit cloud of Peak R, at the true place and at 50 moved places.
Moving the cloud is done by turning every tracklet back by the same rotation. Usage: itf.py [ORBITPKL] [OUT]"""
import sys,gzip,pickle,json,datetime,collections,os,time; sys.path[:0]=['/home/user/tess-moving-objects','/home/user/tess-moving-objects/results/followup/code_d']
import numpy as np
from search import followup as f, known, orbit
from refit import model
from scipy.spatial import cKDTree
from scipy.stats import chi2 as c2d
from astropy.time import Time
import astropy.units as u; from astropy.coordinates import EarthLocation
D='/home/user/data/fu/s0011_1_2_fast_224_1538/'
h,S=pickle.load(open(D+'orbit.pkl','rb')); T0=2457000+S['t0']; m0=T0-2400000.5; chi=model(S)
oc=known.cached('ObsCodes.html','https://www.minorplanetcenter.net/iau/lists/ObsCodes.html'); SITE={}
for l in open(oc,encoding='latin1'):
    try: SITE[l[:3]]=(float(l[4:13]),float(l[13:21]),float(l[21:30]))
    except ValueError: pass
print('stations',len(SITE),flush=True)
def observer(mjd,code):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; o=(known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU; lo,rc,rs=SITE[code]; a=6378137.; g=EarthLocation.from_geocentric(rc*np.cos(np.radians(lo))*a*u.m,rc*np.sin(np.radians(lo))*a*u.m,rs*a*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au); return jd,o+g
# ---- tracklets
fn=D+'itf_tracks.pkl'; days=np.arange(-2700,2800,5.)
rng=np.random.default_rng(0); C=f.Cloud(S,2000,-2720,2820,h=8.)
cen=[]; rad=[]
for d in days:
    U=C.at(m0+d); m=np.median(U,1); m/=np.linalg.norm(m); cen.append(m); rad.append(np.degrees(np.arccos(np.clip(m@U,-1,1))).max())
cen=np.array(cen); rad=np.array(rad)
if not os.path.exists(fn):
    T=collections.defaultdict(list); dc={}; o0=datetime.date(1858,11,17); n=0
    with gzip.open('/home/user/data/mpc/itf.txt.gz','rt',encoding='latin1') as fh:
        for l in fh:
            k=l[15:25]; j=dc.get(k)
            if j is None:
                try: j=(datetime.date(int(k[:4]),int(k[5:7]),int(k[8:10]))-o0).days
                except ValueError: j=-1
                dc[k]=j
            if j<m0-2690 or j>m0+2780 or l[14] in 'sRrvXx' or l[77:80] not in SITE: continue
            try: ra=15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600); de=int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600; t=j+float('0'+l[25:32].strip())
            except ValueError: continue
            de=-de if l[44]=='-' else de; q=int((j-m0+2702.5)//5); x=known.sky2unit(ra,de)
            if x@cen[q]<np.cos(np.radians(min(rad[q]+13,179))): continue
            n+=1; mg=l[65:70].strip(); T[l[5:12],l[77:80],k].append((t,ra,de,float(mg) if mg.replace('.','').isdigit() else np.nan,len(l[38:44].strip()),len(l[51:56].strip()),l[70]))
    print('observations kept',n,'tracklets',len(T),flush=True); pickle.dump(dict(T),open(fn,'wb'))
T=pickle.load(open(fn,'rb'))
if '--load' in sys.argv: sys.exit()
if '--inject' in sys.argv:      # made-up tracklets on random orbits of the cloud, 0.3" errors
    r2=np.random.default_rng(5); C2=f.Cloud(S,200,-2720,2820,seed=77,h=8.); T={}
    for j in range(200):
        t0_=m0+(r2.uniform(-60,60) if j<50 else r2.uniform(-400,400) if j<100 else r2.uniform(-2600,2700)); L=[]
        for q in range(3):
            tq=t0_+q*20/1440; jd,o=observer(tq,'F51'); a,b=known.unit2sky(C2.O.seen(jd,o)[0][:,j:j+1]); L.append((tq,float(a[0]+r2.normal()*.3/3600/np.cos(np.radians(b[0]))),float(b[0]+r2.normal()*.3/3600),22.,6,5,'V'))
        T[f'INJ{j:04d}','F51','x']=L
# ---- predicted magnitude: V 21.9 at mid-sector
def mag0(X,o,s):
    r=np.linalg.norm(X-s[:,None],axis=0); d=np.linalg.norm(X-o[:,None],axis=0); R=np.linalg.norm(o-s); a=np.degrees(np.arccos(np.clip((r*r+d*d-R*R)/(2*r*d),-1,1))); return 5*np.log10(r*d)+.05*a
# ---- rotations: ecliptic longitude by 3 to 12 deg either way, latitude up to 3 deg
eps=np.radians(23.4392911); pole=np.array([0,-np.sin(eps),np.cos(eps)])
def rot(ax,an):
    ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(an)*K+(1-np.cos(an))*K@K
SH=[(0.,0.)]+[(float(rng.choice([-1,1])*rng.uniform(3,12)),float(rng.uniform(-3,3))) for _ in range(50)]
keys=sorted(T,key=lambda k:T[k][0][0]); print('tracklets',len(keys)); t1=time.time(); cand=[]; nt=0
last=None
for n_,k in enumerate(keys):
    v=sorted(T[k]); t=np.array([x[0] for x in v])
    if len(v)<2 or t[-1]-t[0]<10/1440: continue
    X=known.sky2unit(np.array([x[1] for x in v]),np.array([x[2] for x in v])); tm=t.mean(); xm=X.mean(1); xm/=np.linalg.norm(xm); w=((X-xm[:,None])*(t-tm)).sum(1)/((t-tm)**2).sum()   # rad/day
    A=np.linalg.norm(w)*206265/24
    if A>45: continue
    sg=.5 if v[0][4]<5 or v[0][5]<4 else .3; ew=max(sg/np.sqrt(((t-tm)**2).sum())/24,.05); nt+=1    # "/h
    kk=round(tm*24)/24
    if last is None or last[0]!=(kk,k[1]):
        jd,o=observer(kk,k[1]); U=C.O.seen(jd,o)[0]; jd2,o2=observer(kk+1/24,k[1]); W=(C.O.seen(jd2,o2)[0]-U)*24; tr=cKDTree(U[:, ::1].T); last=((kk,k[1]),U,W,tr); sp=np.median(tr.query(U.T[::20],k=2)[0][:,1])*206265
    _,U,W,tr=last; mg=np.nanmedian([x[3] for x in v]) if any(np.isfinite(x[3]) for x in v) else np.nan
    lat=np.cross(pole,xm)
    Q=np.array([rot(np.cross(xm,pole),np.radians(b))@rot(pole,np.radians(a)) for a,b in SH]); P=Q@xm; WW=Q@w
    # move the cloud from kk to tm
    dd,ii=tr.query(P-WW*(tm-kk),k=3); ok=(dd[:,0]*206265<max(20,4*sp)+3)
    for s in np.where(ok)[0]:
        dw=np.linalg.norm(W[:,ii[s]]-WW[s][:,None],axis=0).min()*206265/24
        if dw<1.5+4*ew: cand.append((s,k,tm,P[s],WW[s],ew,sg/np.sqrt(len(v)),mg,int(ii[s][0]),float(dd[s,0]*206265),float(dw),len(v),float(t[-1]-t[0]),float(A)))
    if n_%20000==0: print('tracklet',n_,'of',len(keys),'candidates',len(cand),round(time.time()-t1),'s',flush=True)
print('tracklets with a motion',nt,'preselected at the true place',sum(c[0]==0 for c in cand),'at 50 moved places',sum(c[0]>0 for c in cand),flush=True)
pickle.dump((SH,cand),open(D+('itf_cand_inj.pkl' if '--inject' in sys.argv else 'itf_cand.pkl'),'wb'))
# ---- full fit
def fitone(c):
    s,k,tm,x,w,ew,ep=c[:7]; code=k[1]; E=np.cross([0,0,1.],x); E/=np.linalg.norm(E); N=np.cross(x,E); a=observer(tm-.01,code); b=observer(tm+.01,code)
    def res(p):
        q=orbit.pack(S['frame'],p,np.zeros(len(p))); lo,hi=min(m0,tm)-25,max(m0,tm)+25; Ob=orbit.Orbits(q['bary'],q['jd'],lo+2400000.5,hi+2400000.5,h=8.); u1,u2=Ob.seen(*a)[0],Ob.seen(*b)[0]; um=(u1+u2)/2; wm=(u2-u1)/.02
        return np.array([E@(um-x[:,None])*206265/max(ep,.15),N@(um-x[:,None])*206265/max(ep,.15),E@(wm-w[:,None])*206265/24/ew,N@(wm-w[:,None])*206265/24/ew]),q
    idx=c[8]; p=PP[idx].copy(); ch=S['chain']; L=np.linalg.cholesky(np.cov(ch[:,:4].T)); st=np.r_[ch[:,:4].std(0),.02,3e-5]
    def tess(p): return TW(p)
    best=None
    for it in range(12):
        B=np.repeat(p[None],7,0); 
        for j in range(6): B[j+1,j]+=st[j]*.05
        r,q=res(B); R=np.vstack([r,tess(B)]); c2=(R[:,0]**2).sum()
        if best is None or c2<best[0]-1e-3: best=(c2,p.copy(),{a:float(v[0]) for a,v in q['el'].items()},float(q['delta'][0])); fail=0
        else:
            fail+=1
            if fail>2: break
        J=(R[:,1:]-R[:,:1])/(st*.05); dx=np.linalg.lstsq(J*st,-R[:,0],rcond=1e-6)[0]; dx*=min(1,3/np.abs(dx[4:]).max()/1.) if np.abs(dx[4:]).max()>3 else 1; p=p+dx*st
    return best
ch=S['chain']; l0,g0,sl,sg_=ch[:,4].mean(),ch[:,5].mean(),ch[:,4].std(),ch[:,5].std()
B_=lambda p:np.c_[np.ones(len(p)),(u_:=(p[:,4]-l0)/sl),(v_:=(p[:,5]-g0)/sg_),u_*u_,u_*v_,v_*v_,u_**3,u_*u_*v_,u_*v_*v_,v_**3]
K=np.linalg.lstsq(B_(ch),ch[:,:4],rcond=None)[0]; Li=np.linalg.inv(np.linalg.cholesky(np.cov((ch[:,:4]-B_(ch)@K).T))); TW=lambda p:Li@(p[:,:4]-B_(p)@K).T
PP=C.q['p']; sun=lambda jd:known.sun_state(jd)[0][0]; o0=known.tess(11)(S['t0']); M0=float(np.median(mag0(S['bary'][:,:3].T,o0,sun(T0)))); out=[]; t1=time.time()
for j,c in enumerate(cand):
    try: b=fitone(c)
    except Exception as e: print('fit failed',c[1],str(e)[:80]); continue
    jd,o=observer(c[2],c[1][1]); q=orbit.pack(S['frame'],b[1][None],np.zeros(1)); Ob=orbit.Orbits(q['bary'],q['jd'],min(jd,T0)-25,max(jd,T0)+25,h=8.); X=Ob.seen(jd,o); d=float(X[1][0])
    r=None
    if np.isfinite(d): pm=21.9+float(mag0((o+d*X[0][:,0])[:,None],o,sun(jd))[0])-M0
    out.append(dict(shift=int(c[0]),name=c[1][0],site=c[1][1],date=c[1][2],day=round(c[2]-m0,3),n=c[11],dt_h=round(c[12]*24,2),rate=round(c[13],2),mag=round(float(c[7]),1),pred=round(pm,2),chi2=round(float(b[0]),2),delta=round(b[3],3),near=round(c[9],1),dw=round(c[10],2),**{a:round(v,3) for a,v in b[2].items()}))
    if j%200==0: print('fit',j,'of',len(cand),round(time.time()-t1),'s',flush=True)
json.dump(dict(shifts=SH,rows=out),open('itf_inject.json' if '--inject' in sys.argv else 'itf.json','w'),indent=0)
good=[r for r in out if r['chi2']<c2d.isf(.01,2) and 5.3<r['delta']<6.0 and r['a']>0 and r['e']<1]; gm=[r for r in good if np.isfinite(r['mag']) and abs(r['mag']-r['pred'])<1.2]
for nme,g in (('fit',good),('fit and magnitude',gm)):
    for wn,lo,hi in (('A within 60 d',0,60),('B 60 to 400 d',60,400),('B beyond 400 d',400,9999)):
        w=[r for r in g if lo<=abs(r['day'])<hi]; print(nme,wn,'true place',sum(r['shift']==0 for r in w),'mean of 50 moved places',sum(r['shift']>0 for r in w)/50)
for r in sorted((r for r in gm if r['shift']==0),key=lambda r:abs(r['day'])): print(r)

"""Own joint fits. usage: pairs2.py A11|A14 out.json report-dir [unn|itf|cmt ...]"""
import sys,json,time
from core import *
from screen import parse,load,tables,compare,ET,EDT,TS,H,SG
from scipy.stats import chi2
import os; FULL=os.environ.get('FULL','').split(',') if os.environ.get('FULL') else []
O,OUT,REP=sys.argv[1:4]; which=sys.argv[4:]
ours=json.load(open(HERE+'/ours.json'))[O]; me=psv_obs(read_psv(REP+'/mpc-final/TMOA%02d.psv'%int(O[1:]))); Y0=np.array(ours['state']); E0=ours['epoch']
L=[(O,Y0,E0,np.array(ours["cov"]))]
tab,gs,sig=tables(L)
K=[k for k in json.load(open(HERE+'/kept.json')) if k['obj']==O]
def lines2obs(ls,s=None,keep=None):
    b=np.frombuffer(('\n'.join(l.ljust(80)[:80] for l in ls)+'\n'+' '*81).encode('latin1'),np.uint8); jd,ra,de,sat=parse(b,np.arange(len(ls))*81)
    m=np.isfinite(jd)&np.isfinite(ra)&(jd>2433282.5); m&=np.array([l[14] not in 'svrRXx' for l in ls]); sg=np.where(jd<2449718.5,2.,.5)
    return Obs(jd[m],ra[m],de[m],sg[m],sg[m],[l[77:80] for l,q in zip(ls,m) if q],sat[m])
def unp(c): return int(c) if c.isdigit() else ord(c)-55
def orb(l):
    e=l[20:25]; Y=(unp(e[0])*100+int(e[1:3])); ep=2451544.5+ (np.datetime64('%d-%02d-%02d'%(Y,unp(e[3]),unp(e[4])))-np.datetime64('2000-01-01')).astype(int)
    M,w,N,i,ec,n,a=[float(l[p:q]) for p,q in ((26,35),(37,46),(48,57),(59,68),(70,79),(80,91),(92,103))]; q=a*(1-ec); nn=np.sqrt(GM[0]/a**3); return from_el(q,ec,i,N,w,ep-np.radians((M+180)%360-180)/nn,ep),ep
CM={}
for l in open(HERE+'/paircmt.txt'):
    from datetime import date
    Y,M,D=int(l[14:18]),int(l[19:21]),float(l[22:29]); T=2451544.5+(date(Y,M,int(D))-date(2000,1,1)).days+D%1; a=l[81:89]; ep=2451544.5+(date(int(a[:4]),int(a[4:6]),int(a[6:]))-date(2000,1,1)).days
    CM[l[:5]]=(from_el(float(l[30:39]),float(l[41:49]),float(l[71:79]),float(l[61:69]),float(l[51:59]),T,ep),ep)
UN={}; OR={l[:7]:orb(l) for l in open(HERE+'/orball.txt')}
for l in open(HERE+'/unnall.txt',encoding='latin1'): UN.setdefault(l[5:12],[]).append(l.rstrip('\n'))
CO={}
for l in open(HERE+'/pairobs.txt',encoding='latin1'):
    if l[4] =='P': CO.setdefault(l[:5],[]).append(l.rstrip('\n'))
def off(y,ep,ob,h):
    r=resid(y,ep,ob,h); return np.hypot(r[:ob.n],r[ob.n:])
def rms(r,n): return float(np.sqrt((r[:n]**2+r[n:]**2).mean()))
def safe(*a,**k):
    try:
        f=fit(*a,**k); return f if np.isfinite(f['c']) else None
    except Exception: return None
def joint(th,starts,h,sh):
    """fit both sets together from several starts; anneal the weight of the set the start does not come from"""
    J=me+th; s=np.concatenate([np.full(me.n,sh),np.zeros(th.n)]); best=None
    for y,ep,w in starts:
        for fac in (1e4,1e2,10,1) if w else (1,):
            Q=J.sub(np.arange(J.n)); m=np.arange(J.n)<me.n; k=np.where(m if w=='th' else ~m,fac,1.); Q.sr=J.sr*k; Q.sd=J.sd*k
            f=safe(y,ep,Q,h=h,shared=s*(fac if w=='th' else 1),itmax=60 if fac==1 else 15,lam=1e-3)
            if f is None: break
            y=f['y']
        if f and (best is None or f['c']<best['c']): best=f
    if best is None: return None
    r=best['r']; n=J.n; ix=np.r_[np.arange(me.n),n+np.arange(me.n)]; it=np.r_[np.arange(me.n,n),n+np.arange(me.n,n)]; ep=best['ep']
    W=whiten(me,sh); co=float((W(r[ix])**2).sum()); el=elements(best['y'],ep)
    return dict(conv=best['conv'],chi2_ours=co,p_ours=float(chi2.sf(co,2*me.n-6)),max_ours=float(abs(W(r[ix])).max()),rms_theirs=rms(r[it],th.n),chi2_all=float(best['c']),el={k:round(float(v),3) for k,v in el.items()})
def straight(th):
    x=th.jd-th.jd.mean(); n=th.n; r=[]
    for c in ((th.ra-th.ra[0])*np.cos(th.dec),th.dec-th.dec[0]): 
        p=np.polyfit(x,c*AS,1) if n>2 else np.polyfit(x,c*AS,min(1,n-1)); r.append(c*AS-np.polyval(p,x))
    return rms(np.concatenate(r),n)
F1=fit(Y0,E0,me,shared=.1,itmax=20); s1=1.0
res=[]; done=set(); print(O,'shared .1 fit chi2 %.2f'%F1['c'],{k:round(float(v),3) for k,v in elements(F1['y'],E0).items()},flush=True)
for k in sorted(K,key=lambda k:k['sep']/k['lim']):
    l=k['list']; key=k['lines'][0][5:12] if l!='cmt' else k['lines'][0][:5]
    if l not in which or (l,key) in done: continue
    if l=='cmt' and key not in CM: continue
    done.add((l,key)); t=time.time(); d=dict(obj=O,list=l,name=key,tracklet_jd=k['jd'],sep=k['sep'],lim=k['lim'],motion=k['motion'])
    near=lines2obs(k['lines']); 
    if l=='itf': th=near; h=4; d['rms_alone']=straight(th); st=[(Y0,E0,None),(Y0,E0,'us')]
    else:
        full=lines2obs(UN[key] if l=='unn' else CO[key]); a,ep=(OR.get(key) or (None,None)) if l=='unn' else CM[key]
        # (b) their other nights against our place
        hit,of=compare(full.tt,full.jd,np.degrees(full.ra),np.degrees(full.dec),np.full((full.n,3),np.nan),np.full((full.n,3),np.nan),ET,EDT,T0,tab,TS,H,sig,gs[0],SG,300.)
        x=np.hypot(of[:,0,0],of[:,0,1]).astype(float); S=3*np.interp(full.tt,gs,sig[0]); ok=S<3600; li=30+5*S; ng=np.floor(full.jd)
        d['other']=dict(nights_total=len(set(ng)),nights_S_under_1deg=len(set(ng[ok])),inside=len(set(ng[ok&(x<=li)])),farther_than_10_limits=len(set(ng[ok&(x>10*li)])),median_offset_deg=float(np.median(np.minimum(x[ok],3.6e5))/3600) if ok.any() else None)
        if a is None: d['note']='no orbit in the orbit file'; print(json.dumps(d,default=float)); res.append(d); continue
        h=2 if l=='unn' else 1
        q=off(a,ep,me,h); d['their_orbit_misses_ours_arcsec']=[float(q.min()),float(q.max())]
        if l=='cmt': 
            m=full.jd>2451545. if key!='0001P' else full.jd>2446000; m&=full.jd<2461500; full=full.sub(m)
        m=np.arange(full.n) if full.n<=150 else np.unique(np.linspace(0,full.n-1,150).astype(int)); th=full.sub(m)
        # (a) fit to them alone, from the published orbit, wrong points out
        f=safe(a,ep,th,h=h,itmax=25,lam=1e-6)
        if f:
            z=np.hypot(f['r'][:th.n],f['r'][th.n:]); g=z<=max(.5,3*float(np.median(z))*1.2); 
            if g.sum()>=6 and not g.all(): th=th.sub(g); d['left_out']=int((~g).sum()); f=safe(f['y'],ep,th,h=h,itmax=25,lam=1e-6)
        d.update(n_used=th.n,rms_alone=rms(f['r'],th.n) if f else None,alone_conv=f and f['conv']); y1=f['y'] if f else a
        q=off(y1,ep,me,h); d['their_fit_misses_ours_arcsec']=[float(q.min()),float(q.max())]; st=[(y1,ep,'th'),(Y0,E0,'us'),(Y0,E0,None)]
        # the near tracklet alone, with ours
        d['near_night']=joint(near,[(Y0,E0,None),(Y0,E0,'us')],4,.1); d['near_night_rms_alone']=straight(near)
    if FULL and l=='unn' and key not in FULL: d['joint_note']='joint fit of the full set not run'; res.append(d); print(json.dumps(d,default=float),flush=True); json.dump(res,open(OUT,'w'),indent=0,default=float); continue
    for sh in (0.,.1): d['joint_shared_%.1f'%sh]=joint(th,st,h,sh)
    d['sec']=round(time.time()-t,1); res.append(d); print(json.dumps(d,default=float),flush=True); json.dump(res,open(OUT,'w'),indent=0,default=float)
print('done')

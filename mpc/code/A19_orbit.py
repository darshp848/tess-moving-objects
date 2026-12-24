"""A19 (TMOA19): orbit of the kept DECam positions alone (Sun, eight planets and Pluto, light time, W84), each night left out, known-object test, H, then TESS as a comparison."""
import sys,json,numpy as np; sys.path.insert(0,'.'); sys.path.insert(0,'../..')
import A19_orbx as orb
from scipy.stats import chi2 as X2
from astropy.time import Time
J0=2458530.5; RC,RS,LON=0.865572*6378.137/orb.AU,-0.499793*6378.137/orb.AU,289.19358
def site(m):
    from astropy.coordinates import EarthLocation
    import astropy.units as u
    t=Time(np.atleast_1d(m),format='mjd',scale='utc'); A=6378137.0; l=np.radians(LON); loc=EarthLocation.from_geocentric(A*.865572*np.cos(l)*u.m,A*.865572*np.sin(l)*u.m,A*-.499793*u.m); p,_=loc.get_gcrs_posvel(t); jd=t.tdb.jd; return orb.earth(jd).T+p.xyz.to_value(u.au).T,jd
class Fit2(orb.Fit):
    """errors per axis"""
    def __init__(s,rows):
        s.rows=rows; P,jd=site([r[0] for r in rows]); super().__init__([(jd[k],P[k],r[1],r[2],1.) for k,r in enumerate(rows)],J0); s.sx=np.array([r[3] for r in rows]); s.sy=np.array([r[4] for r in rows])
    def res(s,XX):
        _,dx,dy=super().res(XX); return np.concatenate([dx/s.sx,dy/s.sy],1),dx,dy
def el(F):
    E=orb.elements(F.X,J0); rng=np.random.default_rng(2); D=[orb.elements(x,J0) for x in rng.multivariate_normal(F.X,F.cov,4000)]; o={}
    for k in E:
        v=np.array([d[k] for d in D]); o[k]=(float(E[k]),*[float(z) for z in np.nanpercentile(v,[2.5,97.5])])
    o['sd']={k:float((o[k][2]-o[k][1])/3.92) for k in E}; o['unbound']=float(np.mean([d['e']>=1 for d in D])); return o
def do(rows,dists=(20,25,32)):
    F=Fit2(rows); F.best(dists=dists); r,dx,dy=F.res(F.X); return F,-dx[0],-dy[0]
def show(t,F,dx,dy,names):
    n=2*len(dx); p=X2.sf(F.chi2,n-6) if n>6 else np.nan; e=el(F); rms=float(np.sqrt(np.mean(np.r_[dx,dy]**2)))
    print(f'{t}: chi2 {F.chi2:.2f} for {n} numbers, p {p:.3f}, rms {rms:.3f}; starts {F.tries}'); print('  ',' '.join(f'{k} {e[k][0]:.5f}+-{e["sd"][k]:.5f} ({e[k][1]:.4f}..{e[k][2]:.4f})' for k in('a','e','q','i','node','peri','M','r')),'unbound',e['unbound'])
    for nm,a,b,r in zip(names,dx,dy,F.rows): print(f'    {nm} res {a:+.3f} {b:+.3f} err {r[3]:.3f} {r[4]:.3f}')
    return dict(chi2=float(F.chi2),n=n,p=float(p),rms=rms,el=e)
def off(ra,de,ra0,de0): return ((ra-ra0+180)%360-180)*np.cos(np.radians(de0))*3600,(de-de0)*3600
if __name__=='__main__':
    KEPT=json.load(open('kept.json')); R={c:json.load(open(f'm_{c}.json')) for c in KEPT}; rows=[(R[c]['mjd'],R[c]['ra'],R[c]['dec'],*R[c]['rms']) for c in KEPT]; nm=[R[c]['image']+' '+R[c]['band'] for c in KEPT]; out={}
    # known object first: 2008 KV42 (Drac), backward, places from Horizons at the same times
    from orbtest import hz
    try:
        h=hz('DES=2008 KV42;',[r[0] for r in rows],q='1'); rng=np.random.default_rng(5); K=[(r[0],float(x[3]),float(x[4]),r[3],r[4]) for r,x in zip(rows,h)]; F,dx,dy=do(K,(28,33,38)); out['known_exact']=show('2008 KV42, exact places',F,dx,dy,nm)
        K2=[(k[0],k[1]+rng.normal()*k[3]/3600/np.cos(np.radians(k[2])),k[2]+rng.normal()*k[4]/3600,k[3],k[4]) for k in K]; F,dx,dy=do(K2,(28,33,38)); out['known_noise']=show('2008 KV42, with our errors',F,dx,dy,nm)
    except Exception as e: print('known object failed',repr(e)[:200])
    F,dx,dy=do(rows); out['all']=show('A19 all kept',F,dx,dy,nm); out['all'].update(state=F.X.tolist(),cov=F.cov.tolist(),res=[[float(a),float(b)] for a,b in zip(dx,dy)]); FA=F
    json.dump(out,open('orbit.json','w'),indent=1)
    nights=sorted({int(r[0]) for r in rows}); out['leave']={}
    for n in nights:
        k=[i for i,r in enumerate(rows) if int(r[0])!=n]; G=Fit2([rows[i] for i in k]); G.best(dists=(20,25,32)); X,c=G.solve(FA.X.copy()); 
        L=[i for i in range(len(rows)) if i not in k]; P,jd=site([rows[i][0] for i in L]); pr=G.predict(jd,P,n=3000); e=el(G); D=[]
        for i,q in zip(L,pr):
            d=np.array(off(rows[i][1],rows[i][2],q['ra'],q['dec'])); C=np.array(q['cov'])+np.diag([rows[i][3]**2,rows[i][4]**2]); D.append(dict(image=nm[i],d=d.tolist(),pred_major=q['major'],pred_minor=q['minor'],pa=q['pa'],sigma=float(np.sqrt(d@np.linalg.inv(C)@d))))
        out['leave'][Time(n,format='mjd').isot[:10]]=dict(chi2=float(c),el=e,miss=D); print('without',Time(n,format='mjd').isot[:10],'chi2 %.2f a %.1f+-%.1f (%.0f..%.0f) e %.4f+-%.4f q %.3f+-%.3f i %.4f node %.4f unbound %.3f'%(c,e['a'][0],e['sd']['a'],e['a'][1],e['a'][2],e['e'][0],e['sd']['e'],e['q'][0],e['sd']['q'],e['i'][0],e['node'][0],e['unbound'])); [print('    ',z['image'],np.round(z['d'],3),'pred err %.3f x %.3f'%(z['pred_major'],z['pred_minor']),'sigma %.2f'%z['sigma']) for z in D]
    # excluded edge images, masked-column fit, against the orbit
    P=[]; mf=json.load(open('maskfit.json')); out['excluded']={}
    for c in ('729408-S13','729409-S13'):
        m=json.load(open(f'm_{c}.json')); p,jd=site([m['mjd']]); q=FA.predict(jd,p)[0]; a=off(m['ra'],m['dec'],q['ra'],q['dec']); b=off(mf[c]['ra'],mf[c]['dec'],q['ra'],q['dec']); out['excluded'][c]=dict(plain=[float(z) for z in a],masked=[float(z) for z in b]); print('excluded',c,'plain fit',np.round(a,3),'fit without the low columns',np.round(b,3))
    # H, V-free: per band
    sun=lambda jd:orb.body(10,jd); H=[]
    for c in R:
        m=R[c]; p,jd=site([m['mjd']]); T=orb.Traj(FA.X,J0,FA.lo,FA.hi); _,_,d=T.sky(jd,p); x=T.pos(jd-d[0]/orb.C)[0,0]; rh=np.linalg.norm(x-sun(jd[0])); dl=float(d[0,0]); es=np.linalg.norm(p[0]-sun(jd[0])); al=np.arccos((rh**2+dl**2-es**2)/2/rh/dl); t=np.tan(al/2); ph=-2.5*np.log10(.85*np.exp(-3.33*t**.63)+.15*np.exp(-1.87*t**1.22))
        if m['mag']: H.append((m['band'],m['mag']-5*np.log10(rh*dl)-ph,m['mag_err'])); print(c,'r %.3f delta %.3f phase %.2f H_%s %.2f +- %.2f'%(rh,dl,np.degrees(al),*H[-1]))
    out['H']={b:[float(np.mean([h[1] for h in H if h[0]==b])),len([h for h in H if h[0]==b]),float(np.ptp([h[1] for h in H if h[0]==b]))] for b in 'griz' if any(h[0]==b for h in H)}; print(out['H'])
    json.dump(out,open('orbit.json','w'),indent=1)
    # TESS peaks (places at tref from results/records/review_a19/orb_a19.log) and the older orbits
    Tp={'S9':(2458556.047,152.5241,-16.2916),'S35':(2459267.487,147.6735,-22.1008),'S62':(2460001.303,140.4954,-28.1301)}
    for k,(jd,ra,de) in Tp.items():
        o=orb.tess(np.array([jd])); q=FA.predict(np.array([jd]),o,n=1000)[0]; d=off(ra,de,q['ra'],q['dec']); out.setdefault('tess',{})[k]=dict(d=[float(z) for z in d],pred=[q['major'],q['minor']]); print('TESS',k,'peak minus orbit',np.round(d,1),'arcsec; orbit error %.1f x %.1f'%(q['major'],q['minor']))
    m=Time('2026-12-25').mjd; g,jd=orb.geo(m); q=FA.predict(jd,g)[0]; out['now']=q; print('2026-12-25',q)
    json.dump(out,open('orbit.json','w'),indent=1)

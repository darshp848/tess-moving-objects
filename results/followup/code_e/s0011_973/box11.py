"""Boxes for the z 27 peak of S11 1-4 in other sectors. Pointings from image headers. Written before any of those CCDs was loaded."""
from c11 import *; import datetime
rng=np.random.default_rng(0); sub=lambda S,k:{**{a:(v[k] if isinstance(v,np.ndarray) and v.ndim and len(v)==len(S['z']) else v) for a,v in S.items()},'el':{a:v[k] for a,v in S['el'].items()}}
q=lambda v,p:[round(float(x),2) for x in np.percentile(v,p)]
# TESS-only distance curve (worker E, separate code): undivided S/N against distance from TESS; sigma 1.28
D_,Z_=[5,7,8.5,10,12,14,17,40,200],[17,20.5,23.2,25.8,27.7,28.3,28.3,24.,21.6]
S=c.cloud(11,tr(XT),n=20000,sig=8.,seed=3,V=21.26); L=np.interp(np.log(S['delta']),np.log(D_),Z_)/1.28; w=np.exp((L**2-(28.3/1.28)**2)/2); k=rng.choice(20000,6000,p=w/w.sum()); A=sub(S,k); print('neff',1/((w/w.sum())**2).sum())
F=c.cloud(11,tr(XT),n=40000,sig=30.,seed=4,V=21.26); f=np.flatnonzero((F['el']['i']<90)&(F['el']['r']>6)); B=sub(F,f[:6000]); print('forward orbits',len(f))
out=dict(written_utc=datetime.datetime.utcnow().isoformat(timespec='seconds'),by='survey worker E follow-up',status='one sector only: a peak, nothing more',peak='S11 1-4 fast fwd (973.4, 1831.6), z 27.0',important='Pointings are from the image headers, not from FIELDS.csv.',
 model='A backward = bound orbits through the track (8 arcsec per point), weighted with the TESS-only distance curve (14 to 17 au from TESS best). B forward = orbits with i < 90 deg, 30 arcsec per point, NOT weighted: the distance curve disfavours them strongly. N-body, seen from TESS. x, y in trimmed 0-based pixels at btjd (mid-sector). Expected z = 27 x 10^(-0.4 dV) for constant H; it ignores stars and background.',
 rule='A forward peak counts as a match if z >= 6.5 and, moved to btjd with its own speed: x inside x_box, |y - poly(x)| <= tol_px, vx and vy inside v_box. Then the joint fit (tools/c) must give LINK, and the expected number of chance links must be under 0.05. A miss counts only if injections of that V at that place are found.',families={})
sec=[9,10,12,37,38,39,64,65,66,91,92,93]
for nm,S in (('A backward',A),('B forward',B)):
    e=S['el']; fam=dict(r_au=c.pc(e['r']),i_deg=c.pc(e['i']),a_au=c.pc(e['a']),boxes=[]); R=orbit.predict(S,sectors=sec,min_frac=.02,log=lambda *a,**b:print(*a,flush=True) if a and 'no header' in str(a[0]) else None)
    for r in R:
        t=(r['sector'],r['cam'],r['ccd']); h=known.field(*t); W=known.wcs_of(h); m=(h['t0']+h['t1'])/2; T=known.tess(t[0]); O=orbit.Orbits(S['bary'],S['jd'],min(S['jd'].min(),m+2457000)-5,max(S['jd'].max(),m+2457000)+5)
        P=[np.array(known.sky2pix(W,*known.unit2sky(O.seen(m+a+2457000,T(m+a))[0]))) for a in (-.5,0,.5)]; x,y=P[1]; v=P[2]-P[0]; on=np.isfinite(v).all(0)&(x>-50)&(x<2098)&(y>-50)&(y<2098)
        C=np.polyfit(x[on],y[on],3); tol=np.percentile(abs(y[on]-np.polyval(C,x[on])),99)+4; b=lambda u:[round(float(np.percentile(u[on],.5)-.4),2),round(float(np.percentile(u[on],99.5)+.4),2)]
        d=dict(sector=t[0],cam=t[1],ccd=t[2],btjd=round(m,3),share_on_ccd=r['frac'],share_on_ccd_some_time=r['frac_any'],region_len_deg=r['len_deg'],region_width_px=r['wid_px'],ra=r['ra'],dec=r['dec'],x_box=[round(max(-10,np.percentile(x[on],.5)-6)),round(min(2058,np.percentile(x[on],99.5)+6))],y_poly_in_x=[float('%.7g'%a) for a in C],tol_px=round(float(tol),1),y_range=q(y[on],[.5,50,99.5]),v_box=dict(vx=b(v[0]),vy=b(v[1])),speed=q(np.hypot(*v)[on],[.5,50,99.5]),V=r['V'],expected_z=[round(27*10**(-.4*(u-21.26)),1) for u in r['V'][::-1]])
        fam['boxes'].append(d); print(nm,{a:d[a] for a in ('sector','cam','ccd','share_on_ccd','share_on_ccd_some_time','x_box','y_range','tol_px','speed','V','expected_z','region_len_deg','ra','dec')},flush=True)
    out['families'][nm]=fam; json.dump(out,open('/home/user/tess-moving-objects/results/followup/predictions_s0011_973.json','w'),indent=1)

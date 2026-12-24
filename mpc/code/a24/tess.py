"""Orbit of the ground places alone, seen from TESS, against the three blind TESS peaks at their reference times; then a fit with TESS (6 arcsec per axis)."""
import sys; from orbit import *
sys.path.insert(0,sys.argv[1]); from search import known
Q=json.load(open(W+'orbit.json')); x=np.array(Q['state']); PK=[(1,1,1,1338.5,470.8,1339.251),(28,1,2,126.7,1046.1,2074.5),(69,1,4,1066.2,1675.2,3196.258)]; out=[]; J=[];O=[];R=[]
for s,cam,ccd,px,py,t in PK:
    w=known.wcs_of(known.field(s,cam,ccd)); ob=known.tess(s); q=lambda v,u:known.sky2pix(w,*pred(v,np.array([u+2457000]),np.asarray(ob(u)).ravel()[:3][None])[0][:2])
    a=np.array(q(x,t),float).ravel(); b=np.array(q(x,t+.5),float).ravel(); v=(b-a)/.5; d=np.array([px,py])-a; u=v/np.linalg.norm(v)
    p0=pred(x,np.array([t+2457000]),np.asarray(ob(t)).ravel()[:3][None])[0]; r0,d0=p0[:2]; M=np.array([np.array(known.sky2pix(w,r0+1/360/np.cos(np.radians(d0)),d0),float).ravel()-a,np.array(known.sky2pix(w,r0,d0+1/360),float).ravel()-a]).T/10  # px per arcsec
    e=np.linalg.solve(M,d); rt=r0+e[0]/3600/np.cos(np.radians(d0)); dt=d0+e[1]/3600; J.append(t+2457000); O.append(np.asarray(ob(t)).ravel()[:3]); R.append((rt,dt))
    z=dict(sector=s,btjd=t,peak=[px,py],orbit=a.tolist(),along_px=float(d@u),across_px=float(-d[0]*u[1]+d[1]*u[0]),motion_px_day=float(np.linalg.norm(v)),dE_arcsec=float(e[0]),dN_arcsec=float(e[1])); out.append(z); print(z,flush=True)
G=json.load(open(W+'places.json'))['positions']; a=lambda k:np.array([o[k] for o in G]); jd,OB=setup(a('mid')); rm=a('rms'); R=np.array(R)
X,C,r,c2=fit(x,np.r_[jd,J],np.r_[OB,O],np.r_[a('ra'),R[:,0]],np.r_[a('dec'),R[:,1]],np.r_[rm[:,0],[6.]*3],np.r_[rm[:,1],[6.]*3]); n=len(jd)+3; k=np.r_[r[:n-3]*rm[:,0],r[n:-3]*rm[:,1]]; res=dict(peaks=out,with_tess=dict(chi2=c2,n=2*n,el=el(X),ground_rms=float(np.sqrt(np.mean(k**2))),tess_res_arcsec=(np.c_[r[n-3:n],r[-3:]]*6).tolist())); print(res['with_tess']); json.dump(res,open(W+'tess.json','w'),indent=1)

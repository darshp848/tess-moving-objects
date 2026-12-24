"""ZTF stack on every member of the TESS-only orbit family: does an orbit that TESS allows put the source at the predicted place, as a point?"""
import sys,os,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from ztf import *
R='/home/user/tess-moving-objects/review/s2/'
o=json.load(open(R+'tess_orbit_robust14.json')); F=json.load(open(R+'tess_family.json')); T0=o['T0']; JM=2458367.82; jd0,jd1=JM-16,JM+16
S=eph.Sys(jd0-10,jd1+10); orb=Orbit(o['p'],T0,jd0,jd1,S); rows=json.load(open(D+f'list_{jd0:.1f}_{jd1:.1f}.json'))
ok,P,jd,ra,dec,dist=run(orb,rows,verbose=False); t=jd[ok]; g=np.arange(-HALF,HALF+1); E,N=np.meshgrid(g,g); Rr=np.hypot(E,N); out=[]
def peak(sn,r=25):
    m=np.where(Rr<=r,sn,-99); k=np.unravel_index(m.argmax(),m.shape); return float(sn[k]),int(E[k]),int(N[k])
for f in F['family']:
    o2=Orbit(f['p'],T0,jd0,jd1,S); r2,d2,_=o2.ground(t); dx=(r2-ra[ok])*np.cos(np.radians(dec[ok]))*3600; dy=(d2-dec[ok])*3600
    sn,fl,_=snmap(P,None,dx,dy); a=peak(sn); b=peak(snmap(P,t<JM,dx,dy)[0]); c=peak(snmap(P,t>=JM,dx,dy)[0])
    ctrl=max(np.where(np.hypot(E-cx,N-cy)<=25,sn,-99).max() for cx in range(-150,151,50) for cy in range(-150,151,50) if (cx,cy)!=(0,0))
    lab=('d fixed %.1f'%f['dfix']) if 'dfix' in f else 'vr %+.2f'%f['vr']
    print('%s d %.2f TESS chi2 %5.1f | ZTF max S/N %.1f at %+3d E %+3d N | at prediction %.1f | before %.1f (%+d,%+d) after %.1f (%+d,%+d) | control max %.1f'%(lab,f['p'][2],f['chi2'],*a,sn[HALF,HALF],*b,*c,ctrl),flush=True)
    out.append(dict(label=lab,d=f['p'][2],chi2=f['chi2'],peak=a,at_pred=float(sn[HALF,HALF]),before=b,after=c,ctrl=float(ctrl)))
json.dump(out,open(R+'ztf_scan.json','w'),indent=1)

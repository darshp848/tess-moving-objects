"""ZTF stack of the control object (606653) 2018 RR2 with the same code: at JPL's places, and on the path from my TESS chain."""
import sys,os,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
import ztf; from ztf import *
ztf.D='/home/user/work-r/ctrl/ztf/'; os.makedirs(ztf.D,exist_ok=True)
from scipy.ndimage import label
R='/home/user/tess-moving-objects/review/s2/'; o=json.load(open(R+'control_orbit.json')); T0=o['T0']; JM=2458367.82; jd0,jd1=JM-16,JM+16
S=eph.Sys(jd0-10,jd1+10); mine=Orbit(o['p'],T0,jd0,jd1,S)
jpl=eph.vectors('606653;',JM-20,JM+20,'2h')
class J:
    S=S
    def ground(self,jd_utc,site=SITE):
        jd_utc=np.atleast_1d(jd_utc); t=eph.utc2tdb(jd_utc); ob=S.earth(t)[:,:3]+eph.site_offset(jd_utc,*site); return eph.observe(lambda x: jpl(np.atleast_1d(x)),t,ob)
jo=J(); rows=image_list(jo,jd0,jd1); print(len(rows),'images listed',flush=True)
ztf.CLIP=15.
ok,P,jd,ra,dec,dist=run(jo,rows); t=jd[ok]
def mom(m,cx,cy,r=22):
    y,x=np.mgrid[-r:r+1,-r:r+1]; q=m[cy-r:cy+r+1,cx-r:cx+r+1].copy(); k=np.unravel_index(q.argmax(),q.shape); pk=q[k]; L,_=label(q>0.5*pk); q=np.where(L==L[k],q,0); s=q.sum(); mx=(q*x).sum()/s; my=(q*y).sum()/s
    c=np.array([[(q*(x-mx)**2).sum()/s,(q*(x-mx)*(y-my)).sum()/s],[(q*(x-mx)*(y-my)).sum()/s,(q*(y-my)**2).sum()/s]]); ev,evec=np.linalg.eigh(c)
    return 'axes %.1f x %.1f arcsec, long axis PA %.0f, half-max area %d sq arcsec'%(np.sqrt(ev[1]),np.sqrt(ev[0]),np.degrees(np.arctan2(evec[0,1],evec[1,1]))%180,int((q>0).sum()))
sn,fl,_=snmap(P); r1=report(sn,fl,'2018 RR2 at JPL places'); print('   shape:',mom(sn,HALF+r1['E'],HALF+r1['N']))
r2,d2,_=mine.ground(t); dx=(r2-ra[ok])*np.cos(np.radians(dec[ok]))*3600; dy=(d2-dec[ok])*3600
print('my TESS-chain path minus JPL at the image times: E %.1f to %.1f (mean %.1f), N %.1f to %.1f (mean %.1f)'%(dx.min(),dx.max(),dx.mean(),dy.min(),dy.max(),dy.mean()))
s2,f2,_=snmap(P,None,dx,dy); r3=report(s2,f2,'2018 RR2 on my TESS-chain path'); print('   shape:',mom(s2,HALF+r3['E'],HALF+r3['N']))
for nm,sel in (('before',t<JM),('after',t>=JM)):
    s3,f3,_=snmap(P,sel,dx,dy); report(s3,f3,'  my path, '+nm+' mid-sector (%d)'%sel.sum())
json.dump(dict(jpl=r1,mine=r3,n=len(ok)),open(R+'control_ztf.json','w'),indent=1)

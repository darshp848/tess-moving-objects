"""TESS-only orbit family: for each radial speed, refit position, distance and transverse velocity to the robust segment set."""
import sys,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from tess_fit import *
R='/home/user/tess-moving-objects/review/s2/'; o=json.load(open(R+'tess_orbit_robust14.json')); p=np.array(o['p']); NS=14
ra,dec,_=path(p); xy=pix(ra,dec); use=[]
for i,s in enumerate(segments(NS)):
    if i in o['left_out']: continue
    img,err=stack(xy,s); r=gfit(img,err); use.append((s,r[0][1],r[0][2],max(r[1][1],.05),max(r[1][2],.05),r[2]))
r=np.linalg.norm(state(p)[0][:3]-S.b['10'](T0)[:3]); vesc=np.sqrt(2*eph.GMS['10']/r); fam=[]
for fr in np.arange(-0.5,0.501,0.05):
    q=p.copy(); q[5]=fr*vesc; q,c2,e,_=refit(q,xy,use,free=(0,1,2,3,4)); fam.append(dict(vr=float(fr),p=list(q),chi2=float(c2),d_err=float(e[2]))); print('vr %+.2f vesc: d %.3f+-%.3f chi2 %.1f'%(fr,q[2],e[2],c2),flush=True)
# distance scan at vr = 0 too
for d in (6.0,6.1,6.2,6.3,6.5,6.6,6.7,6.8):
    q=p.copy(); q[2]=d; q,c2,e,_=refit(q,xy,use,free=(0,1,3,4)); fam.append(dict(vr=0.,dfix=d,p=list(q),chi2=float(c2))); print('d fixed %.1f vr 0: chi2 %.1f'%(d,c2),flush=True)
json.dump(dict(T0=T0,vesc=vesc,family=fam),open(R+'tess_family.json','w'),indent=1)

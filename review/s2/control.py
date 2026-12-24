"""Control of my whole path on a known object of like speed, distance and brightness on the same CCD: (606653) 2018 RR2
(V 20.8, 7.85 au, 17 px/day). Start = the pipeline's blind track, then my strip, my centroids, my orbit; compare with JPL."""
import sys,json,os,numpy as np
os.environ.update(RDIR='/home/user/work-r/ctrl/',RY0='296',RX0='0')
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from tess_fit import *
from scipy.optimize import least_squares
R='/home/user/tess-moving-objects/review/s2/'
tb=np.array([1354.141372446024,1357.5606738058302,1360.9799751656362,1364.3992765254425,1367.8185778852485,1371.2378792450547,1374.657180604861,1378.076481964667,1381.4957833244732])
tra=np.array([359.3460653894785,359.02516947699155,358.70909786938654,358.39461686984436,358.074595259805,357.7091205721377,357.3547836167907,357.01076208189653,356.6752877270162])
tde=np.array([-9.76480415756359,-9.771374067522022,-9.770876856287082,-9.771757120848292,-9.785974894537881,-9.795464037948461,-9.790168706457434,-9.781915715045901,-9.779985480591602])
tt=2457000+tb-np.interp(tb,btjd,bc); Rb=tess(tt)[:,:3]
p=np.array([tra[4],tde[4],6.9,0.005,0.003,0.0]); sc=np.array([1e-4,1e-4,.05,1e-5,1e-5])
def f0(q):
    pp=p.copy(); pp[:5]+=q*sc; ra,dec,_=path(pp,t=tt,Robs=Rb); return np.r_[(ra-tra)*np.cos(np.radians(tde))*3600,(dec-tde)*3600]/20
o=least_squares(f0,np.zeros(5)); p[:5]+=o.x*sc; print('start from the pipeline track: d %.2f, rms %.1f arcsec'%(p[2],20*np.sqrt(np.mean(o.fun**2))))
NS=14
def meas(p):
    ra,dec,dist=path(p); xy=pix(ra,dec); out=[]
    for s in segments(NS):
        img,err=stack(xy,s); r=gfit(img,err)
        out.append(None if r is None else (s,r[0][1],r[0][2],max(r[1][1],.05),max(r[1][2],.05),r[2],r[0][3]))
    return xy,out
bad=set()
for it in range(6):
    xy,segs=meas(p)
    for i,s in enumerate(segs):
        if s is None or s[5]<4.5 or it>1 and (not 0.6<s[6]<1.5 or abs(s[1])/s[3]>3.5 or abs(s[2])/s[4]>3.5): bad.add(i)
    if it<2: bad={i for i in bad if segs[i] is None or segs[i][5]<4.5}
    use=[s for i,s in enumerate(segs) if i not in bad]; p,chi2,err,cov=refit(p,xy,use,free=(0,1,2,3,4))
    print('it',it,'used',len(use),'d %.3f+-%.3f chi2 %.1f'%(p[2],err[2],chi2),flush=True)
xy,segs=meas(p)
for i,s in enumerate(segs):
    print('  seg %2d'%i,'no fit' if s is None else 't=%.2f S/N %4.1f dx %+.2f+-%.2f dy %+.2f+-%.2f sig %.2f %s'%(btjd[s[0]].mean(),s[5],s[1],s[3],s[2],s[4],s[6],'LEFT OUT' if i in bad else ''))
json.dump(dict(T0=T0,p=list(p),chi2=chi2,left_out=sorted(bad)),open(R+'control_orbit.json','w'))
# compare with JPL: object 606653 barycentric vectors, same observer code
JM=2458367.82; jpl=eph.vectors('606653;',JM-20,JM+20,'2h'); solJ=lambda t: jpl(np.atleast_1d(t))
s,ep=state(p); solM=S.prop(s,ep,(JM-20,JM+20))
for nm,jd in (('from TESS, frame times',tsc[::150]),):
    a1,d1,_=eph.observe(solM,jd,tess(jd)[:,:3]); a2,d2,D2=eph.observe(solJ,jd,tess(jd)[:,:3])
    print(nm,': mine minus JPL, arcsec E:',np.round((a1-a2)*np.cos(np.radians(d2))*3600,1),'N:',np.round((d1-d2)*3600,1),'JPL dist %.3f'%D2.mean())
jdu=JM+np.arange(-16,17,4.)+0.33; t=eph.utc2tdb(jdu); ob=S.earth(t)[:,:3]+eph.site_offset(jdu,-116.8650,33.3563,1712.)
a1,d1,_=eph.observe(solM,t,ob); a2,d2,_=eph.observe(solJ,t,ob)
print('from Palomar, days',np.round(jdu-JM,1)); print('  mine minus JPL, arcsec E:',np.round((a1-a2)*np.cos(np.radians(d2))*3600,1)); print('  N:',np.round((d1-d2)*3600,1))
# along-track and cross-track at mid
vE=(a2[5]-a2[3])*np.cos(np.radians(d2[4]))*3600/8; vN=(d2[5]-d2[3])*3600/8; u=np.array([vE,vN])/np.hypot(vE,vN); dE=(a1-a2)*np.cos(np.radians(d2))*3600; dN=(d1-d2)*3600
print('  motion %.0f arcsec/day at PA %.0f; mine minus JPL along the motion:'%(np.hypot(vE,vN),np.degrees(np.arctan2(vE,vN))%360),np.round(dE*u[0]+dN*u[1],1),'across:',np.round(-dE*u[1]+dN*u[0],1))

"""Shape and growth curve of the ZTF source on the best TESS-allowed orbit (vr -0.05 escape speed), against injected point sources;
sky geometry (direction away from the Sun, direction of motion). The orbit was chosen by ZTF S/N among TESS-allowed ones: exploratory."""
import sys,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from ztf import *
from scipy.ndimage import label
R='/home/user/tess-moving-objects/review/s2/'
F=json.load(open(R+'tess_family.json')); f=[x for x in F['family'] if abs(x['vr']+0.05)<1e-6 and 'dfix' not in x][0]; T0=F['T0']; JM=2458367.82; jd0,jd1=JM-16,JM+16
S=eph.Sys(jd0-10,jd1+10); orb=Orbit(f['p'],T0,jd0,jd1,S); rows=json.load(open(D+f'list_{jd0:.1f}_{jd1:.1f}.json'))
# geometry at mid-sector, from Palomar
jd=np.array([JM-0.5,JM,JM+0.5]); ra,dec,dist=orb.ground(jd); t=eph.utc2tdb(jd)
vE=(ra[2]-ra[0])*np.cos(np.radians(dec[1]))*3600; vN=(dec[2]-dec[0])*3600
ob=S.earth(t[1])[:3]; sun=S.b['10'](t[1])[:3]; obj=orb.sol(np.array([t[1]-dist[1]/eph.C]))[0,:3]
def radec(v): return np.degrees(np.arctan2(v[1],v[0]))%360,np.degrees(np.arcsin(v[2]/np.linalg.norm(v)))
a0,d0=radec(obj-ob); a1,d1=radec(obj+0.01*(obj-sun)/np.linalg.norm(obj-sun)-ob)
paS=np.degrees(np.arctan2((a1-a0)*np.cos(np.radians(d0)),d1-d0))%360
rh=np.linalg.norm(obj-sun); elong=np.degrees(np.arccos(np.dot(sun-ob,obj-ob)/np.linalg.norm(sun-ob)/np.linalg.norm(obj-ob))); phase=np.degrees(np.arccos(np.dot(sun-obj,ob-obj)/rh/np.linalg.norm(ob-obj)))
print('mid-sector: r %.2f au, delta %.2f au, elongation %.1f deg, phase %.2f deg; motion %.1f arcsec/day at PA %.0f; direction away from the Sun on the sky: PA %.0f'%(rh,dist[1],elong,phase,np.hypot(vE,vN),np.degrees(np.arctan2(vE,vN))%360,paS))
g=np.arange(-HALF,HALF+1); E,N=np.meshgrid(g,g)
def mom(m,cx,cy,r=22):
    y,x=np.mgrid[-r:r+1,-r:r+1]; q=m[cy-r:cy+r+1,cx-r:cx+r+1].copy(); k=np.unravel_index(q.argmax(),q.shape); pk=q[k]; L,_=label(q>0.5*pk); q=np.where(L==L[k],q,0); s=q.sum(); mx=(q*x).sum()/s; my=(q*y).sum()/s
    c=np.array([[(q*(x-mx)**2).sum()/s,(q*(x-mx)*(y-my)).sum()/s],[(q*(x-mx)*(y-my)).sum()/s,(q*(y-my)**2).sum()/s]]); ev,evec=np.linalg.eigh(c)
    return pk,int(x[k]),int(y[k]),np.sqrt(ev[1]),np.sqrt(ev[0]),np.degrees(np.arctan2(evec[0,1],evec[1,1]))%180,int((q>0).sum())
ok,P,*_=run(orb,rows,verbose=False); sn,fl,ph=snmap(P)
pk=mom(sn,HALF,HALF); print('source: peak S/N %.1f at %+d E %+d N; rms axes %.1f x %.1f arcsec; long axis PA %.0f; above half maximum %d sq arcsec'%pk)
sx,sy=HALF+pk[1],HALF+pk[2]
# injected point sources of the same magnitude at 8 places, same images
inj=[]; mag=25-2.5*np.log10(fl[sy,sx]); print('point-source magnitude at the peak: r %.2f'%mag)
for dE,dN in ((0,75),(0,-75),(75,0)):
    _,P2,*_=run(orb,rows,inj=(mag,float(dE),float(dN)),verbose=False); s2,_,_=snmap(P2); q=mom(s2,HALF+dE,HALF+dN,r=8); inj.append(q)
    print('  injected r %.2f at (%+d,%+d): peak S/N %.1f at %+d,%+d; axes %.1f x %.1f; PA %.0f; half-max area %d'%(mag,dE,dN,*q))
A=np.array([q[6] for q in inj]); L=np.array([q[3] for q in inj]); print('injected: half-max area median %.0f (max %d); long axis median %.1f (max %.1f). Source: area %d, long axis %.1f'%(np.median(A),A.max(),np.median(L),L.max(),pk[6],pk[3]))
# matched-filter flux with wider kernels: smooth numerator and denominator maps, scale by empty-sky scatter
from scipy.ndimage import gaussian_filter
num=sum(p[0] for p in P).astype(float); 
for fw in (0,4,8,14,24):
    m=gaussian_filter(num,fw/2.355) if fw else num; far=np.hypot(E-pk[1],N-pk[2])>45; sd=1.4826*np.median(abs(m[far]-np.median(m[far]))); z=(m-np.median(m[far]))/sd
    w=np.where(np.hypot(E,N)<=30,z,-99); k=np.unravel_index(w.argmax(),w.shape)
    print('extra smoothing FWHM %2d": S/N at ZTF peak %.1f, at my TESS place %.1f; maximum within 30" %.1f at %+d E %+d N; largest beyond 45" %.1f'%(fw,z[sy,sx],z[HALF,HALF],z[k],E[k],N[k],z[far].max()))
np.save(D+'sn_best.npy',sn.astype('f4'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(9,4.2))
for a_,fw in zip(ax,(0,8)):
    m=gaussian_filter(num,fw/2.355) if fw else num; far=np.hypot(E,N)>45; z=(m-np.median(m[far]))/(1.4826*np.median(abs(m[far]-np.median(m[far]))))
    a_.imshow(z[HALF-60:HALF+61,HALF-60:HALF+61],origin='lower',extent=[-60,60,-60,60],vmin=-3,vmax=7,cmap='gray'); a_.plot(0,0,'r+',ms=12); a_.invert_xaxis(); a_.set_xlabel('arcsec east of my TESS-orbit place'); a_.set_title('ZTF stack, %d images, %s'%(len(P),'PSF filter' if not fw else 'plus 8" smoothing'))
    a_.arrow(40,-45,-12*np.sin(np.radians(245)),12*np.cos(np.radians(245)),color='c',head_width=2); a_.arrow(40,-45,12*np.sin(np.radians(paS)),12*np.cos(np.radians(paS)),color='y',head_width=2)
ax[0].set_ylabel('arcsec north'); plt.tight_layout(); plt.savefig(R+'s2_ztf_own_stack.png',dpi=80)

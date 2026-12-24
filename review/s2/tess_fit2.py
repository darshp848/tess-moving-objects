import sys,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from tess_fit import *
p=np.load(D+'p_fit.npy')
for it in range(4):
    xy,segs,_=measure(p,nseg=10,verbose=False)
    p,chi2,err,cov=refit(p,xy,segs,free=(0,1,2,3,4))
    print('it',it,'ra %.6f dec %.6f d %.3f+-%.3f ve %.6f vq %.6f chi2 %.1f'%(p[0],p[1],p[2],err[2],p[3],p[4],chi2),flush=True)
xy,segs,(ra,dec,dist)=measure(p,nseg=10)
img,err_=stack(xy,np.ones(len(btjd),bool)); k=np.exp(-((np.arange(-7,8)[:,None])**2+(np.arange(-7,8)[None,:])**2)/2/0.9**2); print('total matched S/N at path centre: %.1f'%((k*img/err_**2).sum()/np.sqrt((k*k/err_**2).sum())))
np.save(D+'p_fit.npy',p); np.save(D+'p_cov.npy',cov)
tref=1367.8186; A=np.c_[np.ones(len(btjd)),btjd-tref]; c=np.linalg.pinv(A)@xy
print('my path, straight-line fit in trimmed pixels: x0 %.2f y0 %.2f vx %.3f vy %.3f'%(c[0,0]-44,c[0,1],c[1,0],c[1,1]),' pipeline: 1545.45 1356.01 15.597 -0.767')
i0=np.argmin(abs(btjd-tref)); print('my path at the frame nearest tref (dt %.4f d): x %.2f y %.2f ; RA %.5f Dec %.5f dist %.3f'%(btjd[i0]-tref,xy[i0,0]-44,xy[i0,1],ra[i0],dec[i0],dist[i0]))
print('rms of my path about its straight line (px):',np.std(xy-A@c,axis=0))
# S/N against distance with the other parameters refitted
for d in (5.0,5.6,6.0,6.3,6.6,7.0,7.6,8.5):
    q=p.copy(); q[2]=d; q,chi2,_,_=refit(q,xy,segs,free=(0,1,3,4)); print('d %.1f chi2 of track %.1f'%(d,chi2),flush=True)
# radial speed: refit with vr fixed
r=np.linalg.norm(state(p)[0][:3]-S.b['10'](T0)[:3]); vesc=np.sqrt(2*eph.GMS['10']/r); print('heliocentric distance',r,'escape speed',vesc)
out={}
for fr in (-0.6,-0.3,0,0.3,0.6):
    q=p.copy(); q[5]=fr*vesc; q,chi2,e,_=refit(q,xy,segs,free=(0,1,2,3,4)); out[fr]=list(q); print('vr %.1f vesc: d %.3f+-%.3f chi2 %.1f'%(fr,q[2],e[2],chi2),flush=True)
json.dump(dict(T0=T0,p=list(p),family=out),open('/home/user/tess-moving-objects/review/s2/tess_orbit.json','w'),indent=1)

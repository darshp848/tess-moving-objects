"""Stack MY strip along THEIR path (pipeline geometry, worker B's orbit construction) to see where the source sits on it."""
import sys,os,numpy as np
os.environ['LEAD_DIR']='/home/user/tess-moving-objects'
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2'); sys.path.insert(0,'/home/user/tess-moving-objects')
from tess_fit import *
from search import geom, known
x0,y0,vx,vy,tref=1545.45,1356.01,15.597,-0.767,1367.8186
fd=known.field(2,1,3); w=known.wcs_of(fd); print('their field t0,t1',fd['t0'],fd['t1'])
obs=geom.observer(btjd); T=geom.Tile(w,x0,y0,btjd,obs,tref)
tt=np.arange(fd['t0']+.1,fd['t1'],.25); T2=geom.Tile(w,x0,y0,tt,geom.observer(tt),tref); A=np.linalg.pinv(np.c_[np.ones(len(tt)),tt-tref])[1]; q=np.array([vx,vy])
k=np.exp(-((np.arange(-7,8)[:,None])**2+(np.arange(-7,8)[None,:])**2)/2/0.9**2)
for d in (5.8,6.1,6.38,6.7):
    f=lambda v:A@T2.path(d,v[0],v[1]); v=np.zeros(2); h=1e-4
    for _ in range(5):
        J=np.c_[(f(v+[h,0])-f(v))/h,(f(v+[0,h])-f(v))/h]; v=v+np.linalg.solve(J,q-f(v))
    P=T.path(d,v[0],v[1]); xy=np.c_[x0+P[:,0]+44,y0+P[:,1]]
    img,err=stack(xy,np.ones(len(btjd),bool)); r=gfit(img,err)
    sn0=(k*img/err**2).sum()/np.sqrt((k*k/err**2).sum())
    print('their path, d %.2f: S/N at path centre %.1f ; fitted source at dx %+.2f+-%.2f dy %+.2f+-%.2f px from the path, S/N %.1f, sigma %.2f'%(d,sn0,r[0][1],r[1][1],r[0][2],r[1][2],r[2],r[0][3]))
    if d==6.38:
        np.save(D+'their_xy.npy',xy)
        for s in segments(8):
            im,er=stack(xy,s); rr=gfit(im,er)
            if rr: print('    seg t %.2f S/N %.1f dx %+.2f+-%.2f dy %+.2f+-%.2f'%(btjd[s].mean(),rr[2],rr[0][1],rr[1][1],rr[0][2],rr[1][2]))
# my own path for the same statistic
p=np.load(D+'p_fit.npy'); ra,dec,_=path(p); xy=pix(ra,dec); img,err=stack(xy,np.ones(len(btjd),bool)); r=gfit(img,err); print('my path: S/N at centre %.1f; fitted dx %+.2f+-%.2f dy %+.2f+-%.2f S/N %.1f sigma %.2f'%((k*img/err**2).sum()/np.sqrt((k*k/err**2).sum()),r[0][1],r[1][1],r[0][2],r[1][2],r[2],r[0][3]))
txy=np.load(D+'their_xy.npy'); dd=xy-txy; print('my path minus their path (px): mean dx %+.2f dy %+.2f ; first third %+.2f %+.2f ; last third %+.2f %+.2f'%(*dd.mean(0),*dd[:400].mean(0),*dd[-400:].mean(0)))

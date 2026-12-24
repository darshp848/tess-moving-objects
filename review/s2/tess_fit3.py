"""Robust version: 14 segments, segments whose stacked source is not star-like or lies > 3 sigma off the fit are left out, and the fit repeated."""
import sys,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from tess_fit import *
NS=int(sys.argv[1]) if len(sys.argv)>1 else 14
p=np.load(D+'p_fit.npy'); p[2]=6.4
def meas(p):
    ra,dec,dist=path(p); xy=pix(ra,dec); out=[]
    for s in segments(NS):
        img,err=stack(xy,s); r=gfit(img,err)
        if r is None: out.append(None); continue
        out.append((s,r[0][1],r[0][2],max(r[1][1],.05),max(r[1][2],.05),r[2],r[0][3]))
    return xy,out
bad=set()
for it in range(7):
    xy,segs=meas(p)
    for i,s in enumerate(segs):
        if s is None or s[5]<4.5 or not 0.6<s[6]<1.5 or abs(s[1])/s[3]>3.5 and it>2 or abs(s[2])/s[4]>3.5 and it>2: bad.add(i)
    if it<2: bad={i for i in bad if segs[i] is None or segs[i][5]<4.5}       # shape cuts only once the path is close
    use=[s for i,s in enumerate(segs) if i not in bad]
    p,chi2,err,cov=refit(p,xy,use,free=(0,1,2,3,4))
    print('it',it,'used',len(use),'of',NS,'ra %.6f dec %.6f d %.3f+-%.3f chi2 %.1f'%(p[0],p[1],p[2],err[2],chi2),flush=True)
xy,segs=meas(p)
for i,s in enumerate(segs):
    if s is None: print('  seg',i,'no fit'); continue
    print('  seg %2d t=%.2f S/N %4.1f dx %+.2f+-%.2f dy %+.2f+-%.2f sig %.2f %s'%(i,btjd[s[0]].mean(),s[5],s[1],s[3],s[2],s[4],s[6],'LEFT OUT' if i in bad else ''))
tref=1367.8186; i0=np.argmin(abs(btjd-tref)); w=W[i0]; bc0=np.interp(tref,btjd,bc); ap,dp=w.all_pix2world([[1545.45+44,1356.01]],0)[0]
tt=np.array([2457000+tref-bc0]); ra,dec,dist=path(p,t=tt,Robs=tess(tt)[:,:3]); x=w.all_world2pix([[ra[0],dec[0]]],0)[0]
dE=(ra[0]-ap)*np.cos(np.radians(dp))*3600; dN=(dec[0]-dp)*3600
# error of the position at tref from the covariance (numerical)
J=[]
sc=np.array([1e-4,1e-4,.05,1e-5,1e-5])
for k in range(5):
    q=p.copy(); q[k]+=sc[k]; r2,d2,_=path(q,t=tt,Robs=tess(tt)[:,:3]); x2=w.all_world2pix([[r2[0],d2[0]]],0)[0]; J.append((x2-x)/sc[k])
J=np.array(J).T; C=J@(cov*np.outer(sc,sc))@J.T
print('at tref: trimmed x %.2f+-%.2f y %.2f+-%.2f (pipeline 1545.45, 1356.01); RA %.5f Dec %.5f; mine minus pipeline %.1f" E %.1f" N (%.1f" at PA %.0f); d %.2f au'%(x[0]-44,np.sqrt(C[0,0]),x[1],np.sqrt(C[1,1]),ra[0],dec[0],dE,dN,np.hypot(dE,dN),np.degrees(np.arctan2(dE,dN))%360,p[2]))
np.save(D+f'p_fit_robust{NS}.npy',p); np.save(D+f'p_cov_robust{NS}.npy',cov)
r=np.linalg.norm(state(p)[0][:3]-S.b['10'](T0)[:3]); vesc=np.sqrt(2*eph.GMS['10']/r); fam={}
for fr in (-0.3,0.3):
    q=p.copy(); q[5]=fr*vesc; q,c2,e,_=refit(q,xy,use,free=(0,1,2,3,4)); fam[fr]=list(q); print('vr %.1f vesc: d %.3f chi2 %.1f'%(fr,q[2],c2))
json.dump(dict(T0=T0,p=list(p),cov=cov.tolist(),chi2=chi2,nseg=NS,left_out=sorted(bad),family=fam),open(f'/home/user/tess-moving-objects/review/s2/tess_orbit_robust{NS}.json','w'),indent=1)

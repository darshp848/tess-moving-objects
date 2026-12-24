import sys,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from tess_fit import *
p=np.load(D+'p_fit.npy'); tref=1367.8186
i0=np.argmin(abs(btjd-tref)); w=W[i0]; bc0=np.interp(tref,btjd,bc)
ap,dp=w.all_pix2world([[1545.45+44,1356.01]],0)[0]
print('BARYCORR at tref: %.2f min'%(bc0*1440))
for name,t in (('spacecraft time = BTJD - BARYCORR (right)',2457000+tref-bc0),('BTJD taken as spacecraft TDB (pipeline)',2457000+tref)):
    tt=np.array([t]); ra,dec,dist=path(p,t=tt,Robs=tess(tt)[:,:3]); x=w.all_world2pix([[ra[0],dec[0]]],0)[0]
    dE=(ra[0]-ap)*np.cos(np.radians(dp))*3600; dN=(dec[0]-dp)*3600
    print(name,': RA %.5f Dec %.5f  trimmed x %.2f y %.2f ; mine minus pipeline: dx %.2f dy %.2f px ; %.1f" E %.1f" N, total %.1f" at PA %.0f'%(ra[0],dec[0],x[0]-44,x[1],x[0]-44-1545.45,x[1]-1356.01,dE,dN,np.hypot(dE,dN),np.degrees(np.arctan2(dE,dN))%360))
# motion on the sky at tref
tt=2457000+tref-bc0+np.array([-0.5,0.5]); ra,dec,_=path(p,t=tt,Robs=tess(tt)[:,:3]); vE=(ra[1]-ra[0])*np.cos(np.radians(dec[0]))*3600; vN=(dec[1]-dec[0])*3600
print('motion seen from TESS: %.1f"/day at PA %.1f ; per minute %.3f"'%(np.hypot(vE,vN),np.degrees(np.arctan2(vE,vN))%360,np.hypot(vE,vN)/1440))

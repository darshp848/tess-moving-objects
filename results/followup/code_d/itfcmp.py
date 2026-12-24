import sys,pickle; sys.path.insert(0,'/home/user/fu')
import numpy as np
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
from search import followup as f, known
f.SITE['bok']=(-111.6004,31.9629,2071)   # Kitt Peak, V00
h,S=pickle.load(open(sys.argv[1],'rb')); C=f.Cloud(S,6000,-60,2620,seed=2)
sx=lambda h,m,s:(h+m/60+s/3600)
O=[(19.464675,sx(10,9,44.780)*15,sx(19,20,44.84)),(19.470288,sx(10,9,44.766)*15,sx(19,20,45.28)),(19.475876,sx(10,9,44.748)*15,sx(19,20,45.92)),(19.481461,sx(10,9,44.737)*15,sx(19,20,46.14))]
m=Time('2025-12-01').mjd-1+np.array([o[0] for o in O]); ra=np.array([o[1] for o in O]); de=np.array([o[2] for o in O]); print('mjd',m)
E,N=zip(*[f.offsets(C.at(t,'bok'),r,d) for t,r,d in zip(m,ra,de)]); E,N=np.array(E),np.array(N)   # orbit minus tracklet
_,_,L,W=C.middle(m[0],'bok'); print('region 95% length, width arcmin',round(L,2),round(W,3)); k=np.hypot(E.mean(0),N.mean(0)).argmin(); print('nearest orbit minus tracklet (")',E[:,k].round(2),N[:,k].round(2))
P=np.c_[E.mean(0),N.mean(0)]; c=np.median(P,0); U=np.linalg.svd(P-c,full_matrices=False)[2]; a=(P-c)@U.T; t=(-c)@U.T; cf=np.polyfit(a[:,0],a[:,1],3); r=a[:,1]-np.polyval(cf,a[:,0]); print('along: tracklet',t[0].round(1),'orbits 0.5/50/99.5 %',np.percentile(a[:,0],[.5,50,99.5]).round(1),'share below',(a[:,0]<t[0]).mean().round(3)); print('across: tracklet minus curve',(t[1]-np.polyval(cf,t[0])).round(2),'scatter 0.5/99.5 %',np.percentile(r,[.5,99.5]).round(2))
dt=(m-m.mean()); fit=lambda y: np.polyfit(dt,y,1)[0]; print('speed of orbit minus tracklet, "/day: E',fit(E[:,k]).round(1),'N',fit(N[:,k]).round(1),'error with 0.1" per position',round(.1/np.sqrt((dt**2).sum()),1)); tr=(fit(ra)*3600*np.cos(np.radians(de[0])),fit(de)*3600); print('tracklet speed "/day',np.round(tr,1))

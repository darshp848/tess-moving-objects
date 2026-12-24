import sys; sys.argv=['x','jf.npy']
from pred import *; import orb; orb.SITE['paranal']=(-70.4033,-24.6253,2635)
from pred import obs
x=np.load('jf_x.npy')[None]
for n,m,s in (('VST start',56453.20805,'paranal'),('VST end',56453.29,'paranal'),('DECam 130310',56361.3235,'decam'),('DECam 130505 ',56417.3151,'decam'),('DECam 140627',56835.1396,'decam'),('DECam 140627b',56835.3296,'decam'),('DECam 140630',56838.3206,'decam'),('INT 191023',58779.0505,'geo'),('HSC i2 201018',59140.6104,'cfht'),('HSC Y',59170.48,'cfht'),('HSC r2 a',59172.4749,'cfht'),('HSC r2 b',59172.4820,'cfht'),('HSC r2 c',59172.4883,'cfht'),('HSC z',59191.3773,'cfht'),('HSC z2',59192.2580,'cfht'),('HSC g',59194.4488,'cfht'),('HSC r2 221029a',59881.4019,'cfht'),('HSC r2 221029b',59881.6139,'cfht')):
    p,e=at(m,s); O=orbits(x,min(J0,m+2400000)-10,max(J0,m+2400001)+10); jd,ob=obs(m,s); u=O.seen(jd,ob); q=np.array([at(m+t,s,1)[0] for t in (0,1/24)]); print('%-14s %.5f %+.5f  1s %.1f x %.1f"  r %.2f delta %.2f  motion E %.1f N %.1f "/h'%(n,*p,e[1],e[0],u[2][0],u[1][0],(q[1,0]-q[0,0])*3600*np.cos(np.radians(p[1])),(q[1,1]-q[0,1])*3600))

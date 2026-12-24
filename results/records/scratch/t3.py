import numpy as np
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
eps=np.radians(23.43929); Rx=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]])
v=lambda ra,de:(lambda a,d:np.array([np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)]))(np.radians(ra),np.radians(de))
def earth(b):
    t=Time(b+2457000,format='jd',scale='tdb'); return Rx@(get_body_barycentric('earth',t,ephemeris='builtin').xyz.to_value('au')-get_body_barycentric('sun',t,ephemeris='builtin').xyz.to_value('au'))
P=[(1623.3,1402.3,114.7938,43.8815),(343.1,685.8,126.1258,45.8397),(1704.5,1383.1,114.1762,44.0846),(1647.8,1579.3,114.3298,42.8958),(895.8,1412.6,120.4063,42.8384),(1638.6,1936.6,113.8788,40.8266),(1536.9,529.8,116.9804,48.6707),(331.,364.,127.0036,47.4984),(534.1,725.,124.6108,45.9931),(1120.4,1823.7,117.9621,40.8426),(1875.8,395.7,114.2977,49.8266)]
def tp(e,c):
    z=np.array([0,0,1.]); E=np.cross(z,c);E/=np.linalg.norm(E);N=np.cross(c,E); return np.array([e@E,e@N])/(e@c)
def itp(q,c):
    z=np.array([0,0,1.]); E=np.cross(z,c);E/=np.linalg.norm(E);N=np.cross(c,E); w=c+q[0]*E+q[1]*N; return w/np.linalg.norm(w)
e0=Rx@v(127.0036,47.4984); X=np.array([[p[0]-331,p[1]-364] for p in P]); Y=np.array([tp(Rx@v(p[2],p[3]),e0) for p in P]); w=np.hypot(*X.T)<800
M=np.linalg.lstsq(np.c_[X,X[:,0]**2,X[:,0]*X[:,1],X[:,1]**2],Y,rcond=None)[0][:2]
print('fit',np.degrees(M)*3600, 'S20 known star check')
s47=Rx@v(131.9366,45.5372)
# S47 peak a at tref; published place at 2593.404
import json; J=json.load(open('/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/lk/results/part-p/s0047_1_1_slow.json')); t2=J['tref']; print('tref S47',t2)
d=np.array([1179.9-830.6,886.4-576.2])-np.array([4.443-3.699,.232-.132])*(2593.404-t2)*0
b=itp(d@M,s47)
def test(u1,u2,t1,t2,r1,r2):
    R=[]
    for u,t,r in((u1,t1,r1),(u2,t2,r2)):
        E=earth(t); k=E@u; D=-k+np.sqrt(k*k-E@E+r*r); R.append(E+D*u)
    h=np.cross(*R); return np.degrees(np.arccos(h[2]/np.linalg.norm(h))), np.degrees(np.arccos(R[0]@R[1]/np.linalg.norm(R[0])/np.linalg.norm(R[1]))), h/np.linalg.norm(h)
for nm,u1,u2,rs in(('A13 published places',e0,s47,(31,32,33)),('A14',Rx@v(124.6108,45.9931),b,(36,37,38,39,39.7,40.5,42))):
    for r in rs:
        i,dv,_=test(u1,u2,1855.70,t2,r,r); T=(t2-1855.70)/365.25
        mu=np.radians(dv)/T; # rad/yr -> r^2 mu = 2pi sqrt(p)
        print(nm,'r',r,'i %.2f'%i,'arc %.3f deg'%dv,'p=a(1-e2) %.1f au'%((r*r*mu/2/np.pi)**2))
print('TNO-3 p',53.99*(1-.311**2),'i 27.13 r 39.7;  P9c0002 p',39.85*(1-.226**2),'i 29.01')

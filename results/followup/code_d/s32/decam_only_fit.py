# worker D's own fit: three DECam nights only, own integrator; then TESS places
import sys; sys.path[:0]=['/home/user/tess-moving-objects/tools/d','/home/user/run']
from known import *; from kernels import kick,drift; from search import known as LK
from scipy.optimize import least_squares
from astropy.coordinates import EarthLocation; from astropy.time import Time; import astropy.units as u, json
AU=149597870.7;K=Known('/home/user/data');P=K.spk;sun=lambda j:P[0,10].compute(j)/AU
gm=K2/np.array([6023682.156,408523.7187,328900.56,3098703.59,1047.348625,3497.9018,22902.95,19412.26])
plan=lambda j:np.stack([P[0,k].compute(j)/AU for k in range(1,9)])-sun(j)
L=EarthLocation.from_geodetic(-70.8065*u.deg,-30.169*u.deg,2207*u.m)
D=[('2018-11-01 06:10:00',74.091773,-3.547201),('2019-09-15 08:51:00',77.205609,-.394423),('2019-10-09 08:59:00',77.029156,-.696341)]
J=[Time(d[0],scale='utc').tdb.jd for d in D];O=[(P[0,3].compute(j)+P[3,399].compute(j))/AU+L.get_gcrs_posvel(Time(d[0],scale='utc'))[0].xyz.to_value(u.au) for j,d in zip(J,D)]
S=json.load(open('/home/user/data/s32_state.json'))['S32 1-2 joint'];e0=S['epoch'];s0=np.array(S['state'],float);s0[:3]-=sun(e0);s0[3:]-=(sun(e0+.05)-sun(e0-.05))/.1
def at(y0,j):
    y=y0.copy();n=max(1,int(abs(j-e0)/8)+1);h=(j-e0)/n;t=e0
    for _ in range(n): drift(y,h/2);kick(y,plan(t+h/2),gm,h);drift(y,h/2);t+=h
    return y
sc=np.array([1e-3]*3+[1e-6]*3)
def res(p):
    y=s0+p*sc;r=[]
    for j,o,d in zip(J,O,D):
        q=observe(at(y,j)[None],0.,sun(j),o)[0];ra,de=radec(q[:3]);r+=[(d[1]-ra)*np.cos(np.radians(de))*3600/.1,(d[2]-de)*3600/.1]
    return np.array(r)
f=least_squares(res,np.zeros(6),x_scale=[100,100,100,100,100,100],method='lm',max_nfev=400);y=s0+f.x*sc
print('residuals arcsec',(f.fun*.1).round(3))
def el(y):
    ce,se=np.cos(EPS),np.sin(EPS);R=np.array([[1,0,0],[0,ce,se],[0,-se,ce]]);x,v=R@y[:3],R@y[3:];r=np.linalg.norm(x);h=np.cross(x,v);ev=np.cross(v,h)/K2-x/r;a=1/(2/r-v@v/K2);return a,np.linalg.norm(ev),np.degrees(np.arccos(h[2]/np.linalg.norm(h))),np.degrees(np.arctan2(h[0],-h[1]))%360,r
from kernels import EPS
print('start (TESS only) a e i node r',np.round(el(s0),3));print('DECam three nights only',np.round(el(y),3))
C=np.linalg.pinv(f.jac.T@f.jac)
for sec,m in((32,(814.7,1533.2)),(5,(758.9,696.6))):
    fd=LK.field(sec,1,2);w=LK.wcs_of(fd);t={32:json.load(open('/home/user/tess-moving-objects/results/part-d/s0032_1_2.json'))['tref'],5:json.load(open('/tmp/s5.json'))['tref']}[sec];jd=t+2457000
    def px(y):
        q=observe(at(y,jd)[None],0.,sun(jd),K.obs(jd))[0];return np.array(LK.sky2pix(w,*[np.atleast_1d(v) for v in radec(q[:3])])).ravel()
    p0=px(y);J2=np.array([(px(y+np.eye(6)[k]*sc*.5)-p0)/.5 for k in range(6)]).T;E=np.sqrt(np.diag(J2@C@J2.T))
    print('S',sec,'predicted from DECam only',p0.round(2),'+-',E.round(1),'measured',m)

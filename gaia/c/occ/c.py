import os,sys,json,time;sys.path.insert(0,'/home/user/w/code');os.chdir('/home/user/w')
import numpy as np,pandas as pd,requests
from scipy.interpolate import CubicSpline
import warnings;warnings.filterwarnings('ignore')
from astropy.coordinates import get_body_barycentric,solar_system_ephemeris
from astropy.time import Time
k=0.01720209895;EPS=np.radians(23.4392911)
def kep(el,t):
    e,q,tp,om,w,i=el;om,w,i=np.radians([om,w,i]);dt=np.atleast_1d(t)-tp;a=q/(1-e)
    if e<1:
        M=k*a**-1.5*dt;M=(M+np.pi)%(2*np.pi)-np.pi;E=M+.85*e*np.sign(np.sin(M))
        for _ in range(100):E=E-np.clip((E-e*np.sin(E)-M)/(1-e*np.cos(E)),-.7,.7)
        x=a*(np.cos(E)-e);y=a*np.sqrt(1-e*e)*np.sin(E)
    P=np.array([np.cos(om)*np.cos(w)-np.sin(om)*np.sin(w)*np.cos(i),np.sin(om)*np.cos(w)+np.cos(om)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)])
    Q=np.array([-np.cos(om)*np.sin(w)-np.sin(om)*np.cos(w)*np.cos(i),-np.sin(om)*np.sin(w)+np.cos(om)*np.cos(w)*np.cos(i),np.cos(w)*np.sin(i)])
    r=x[:,None]*P+y[:,None]*Q;c,s=np.cos(EPS),np.sin(EPS);return np.c_[r[:,0],c*r[:,1]-s*r[:,2],s*r[:,1]+c*r[:,2]]
ge=np.load('ga/work/gaia_eph.npy');pl=np.load('ga/work/planets.npy');G=CubicSpline(ge[:,0],ge[:,1:4]);S=CubicSpline(pl[0,:,0],pl[0,:,1:4])
def jac(el,t,obs):
    "partials of (ra cos dec, dec) in arcsec"
    st=np.array([1e-6,1e-6,1e-3,1e-5,1e-5,1e-5]);J=np.zeros((len(t),2,6))
    def rd(e):v=kep(e,t)-obs;r=np.linalg.norm(v,axis=1);return np.arctan2(v[:,1],v[:,0]),np.arcsin(v[:,2]/r),r
    r0,d0,D=rd(el)
    for m in range(6):
        p=el.copy();n=el.copy();p[m]+=st[m];n[m]-=st[m];a=rd(p);b=rd(n)
        J[:,0,m]=((a[0]-b[0]+np.pi)%(2*np.pi)-np.pi)*np.cos(d0)/2/st[m]*206264.8;J[:,1,m]=(a[1]-b[1])/2/st[m]*206264.8
    return J,D,r0,d0
# systematic floor per object from well-determined objects in the official table
o=pd.read_pickle('occ/list.pkl');det=pd.read_csv('/home/user/tess-moving-objects/gaia/c/known-detections.csv.gz')
import glob
from ana2 import load
d=load(['b1','b2']);d=d[d.det&d.good&(d.err<.06)];g=d.groupby('sp').agg(n=('dx','size'),mx=('dx','mean'),my=('dy','mean'),sx=('dx','std'),sy=('dy','std'),err=('err','mean'));g=g[g.n>=25]
sx=np.sqrt(max(0,np.mean(g.mx**2-g.sx**2/g.n)));sy=np.sqrt(max(0,np.mean(g.my**2-g.sy**2/g.n)));nx,ny=g.sx.median(),g.sy.median()
print('objects',len(g),'mean offsets RA,Dec',g.mx.mean().round(4),g.my.mean().round(4),'spread beyond noise',round(sx,4),round(sy,4),'row scatter',nx.round(3),ny.round(3),'JPL 1sig',g.err.median()/3)
T=Time('2027-07-01');solar_system_ephemeris.set('builtin');E=np.array([c.to_value('au') for c in (get_body_barycentric('earth',T)-get_body_barycentric('sun',T)).xyz])[None]
out=[]
for r in o[~o.official].itertuples():
    x=requests.get('https://ssd-api.jpl.nasa.gov/sbdb.api',params=dict(spk=r.spkid,cov='mat',**{'full-prec':1}),timeout=60).json()
    cv=x['orbit'].get('covariance')
    if not cv:print('no covariance',r.full_name);continue
    el={e['name']:float(e['value']) for e in (cv.get('elements') or x['orbit']['elements']) if e['value'] is not None};L=cv['labels'][:6]
    C=np.array(cv['data'],float)[:6,:6];nm=dict(e='e',q='q',tp='tp',node='om',peri='w',i='i');od=[L.index(z) for z in ('e','q','tp','node','peri','i')];C=C[np.ix_(od,od)]
    p=np.array([el.get(nm[z],el.get(z)) for z in ('e','q','tp','node','peri','i')])
    z=d[d.sp==r.spkid] if (d.sp==r.spkid).any() else None
    zz=det[det.sp==r.spkid];t=np.interp(zz.ob.values.astype(float),*[np.load('ga/work/obmt_tcb.npy')[:,j] for j in(0,1)])
    if t.max()<1e5:t=t+2455197.5
    obs=G(t)-S(t);J,D,ra,de=jac(p,t,obs);sep=np.degrees(np.hypot((ra-np.radians(zz.ra.values)+np.pi)%(2*np.pi)-np.pi,de-np.radians(zz.dec.values))).max()*3600
    N=np.zeros((6,6));B=np.zeros((6,2))
    for a in range(len(t)):N+=np.outer(J[a,0],J[a,0])/nx**2+np.outer(J[a,1],J[a,1])/ny**2;B[:,0]+=J[a,0]/nx**2;B[:,1]+=J[a,1]/ny**2
    n=len(t);H=np.diag([n/nx**2+1/sx**2,n/ny**2+1/sy**2]);N2=N-B@np.linalg.inv(H)@B.T     # common offset marginalised
    J1,D1,_,_=jac(p,np.array([T.jd]),E);sc=np.sqrt(np.diag(C));f=lambda A:J1[0]@A@J1[0].T
    inv=lambda N_:np.diag(sc)@np.linalg.inv(np.linalg.inv(C/np.outer(sc,sc))+np.outer(sc,sc)*N_)@np.diag(sc)
    m=lambda A:np.sqrt(np.linalg.eigvalsh(f(A))[-1]);a0,a1,a2=m(C),m(inv(N2)),m(inv(N));km=D1[0]*725.27
    out.append((r.full_name,n,r.r_min,x['orbit']['last_obs'],a0*1e3,a1*1e3,a0*km,a1*km,a1/a0,sep))
o=pd.DataFrame(out,columns='name rows r_min last_obs mas_now mas_with_log km_now km_with_log ratio twobody_check_arcsec'.split());print(o.round(2).to_string());o.round(3).to_csv('occ/occ.csv',index=False)

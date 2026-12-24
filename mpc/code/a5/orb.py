"""Orbit from the measured positions alone. orb.py [exclude ...]"""
import glob; from m5 import *
el=O.el
def rd(ex=(),only=None):
    M=[json.load(open(p)) for p in sorted(glob.glob(S5+'meas_*.json'))]; return [m for m in M if not any(e in m['image'] for e in ex)]
def go(M,x0): return O.fit(x0,np.array([m['mjd_mid'] for m in M]),np.array([m['ra'] for m in M]),np.array([m['dec'] for m in M]),np.array([m['e_ra'] for m in M]),np.array([m['e_dec'] for m in M]))
X0=np.array(json.load(open(f.D+'../../wt/archive-hunt/results/archive/a5_orbit_decam.json'))['state'])
if __name__=='__main__':
    M=rd(sys.argv[1:]); x,C,r,c2=go(M,X0); n=len(M); print({k:round(float(v),5) for k,v in el(x).items()}); print({k:round(v,5) for k,v in O.elerr(x,C,100).items()}); q=r.reshape(2,-1)
    for i,m in enumerate(M): print(m['image'],m['band'],'%+.3f %+.3f  sig %+.1f %+.1f'%(q[0,i]*m['e_ra'],q[1,i]*m['e_dec'],q[0,i],q[1,i]))
    a=np.array([[q[0,i]*m['e_ra'],q[1,i]*m['e_dec']] for i,m in enumerate(M)]); print('chi2 %.1f dof %d rms %.3f %.3f both %.3f'%(c2,2*n-6,*np.sqrt((a**2).mean(0)),np.sqrt((a**2).mean())))

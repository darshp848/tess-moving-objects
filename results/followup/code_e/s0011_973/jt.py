"""Joint N-body orbit of the S11 and S37 tracks."""
from c11 import *; import pickle,joint,nbody,link_ground as l; from scipy.stats import chi2; import datetime
l.ALL={'X':('s0011_1_4',973.4,11)}; K37=json.load(open(c.R+'s0037_1_2_known.json')); B37=json.load(open(c.R+'s0037_1_2.json'))['peaks']
def trk(t,dra=0,dde=0,rev=False):
    O=known.tess(37); ra,de=np.array(t['ra']),np.array(t['dec'])
    if rev: ra,de=ra[::-1],de[::-1]
    u=np.array([known.sky2unit(a+dra/np.cos(np.radians(de[4])),b+dde) for a,b in zip(ra,de)]); b=np.array(t['btjd']); n=u[4]/np.linalg.norm(u[4]); return b-O(b)@n/orbit.C,u,O
D11='/root/work/fu11/'
if __name__=='__main__':
    h=min(K37['fwd'],key=lambda h:abs(h['x']-375.45)); S0=c.cloud(11,tr(XT),n=6000,sig=8.,seed=1)
    for sg in (8.,4.):
        c.SIG=sg; m=joint.J('X',[trk(h['track'])],sig=sg); f,L=m.best(S0,n=6); joint.show(f,m,'sigma %.0f arcsec per path point'%sg); print('   other starts',L,'p %.3f'%chi2.sf(f['chi'],2*m.nt-6),flush=True); pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(f'/root/work/fu11/joint_{sg:.0f}.pkl','wb'))

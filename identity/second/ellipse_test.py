"""Is the error ellipse honest? Fit part of the positions (0.1 arcsec shared per night), predict the rest."""
import sys,json
from core import *
R=sys.argv[1]; o=json.load(open(HERE+'/ours.json')); out={}
for k,lo,hi in (('A2',2455000,2456700),('A24',2457200,2457800),('A27',2458300,2458420),('A5',2458500,2459000),('A1',2457800,2458300),('A32',2459200,2459300)):
    ob=psv_obs(read_psv(R+('/signal3_positions.psv' if k=='A1' else '/mpc-final/TMOA%02d.psv'%int(k[1:])))); m=(ob.jd>lo)&(ob.jd<hi); a=ob.sub(m); b=ob.sub(~m)
    f=fit(np.array(o[k]['state']),o[k]['epoch'],a,shared=.1,itmax=30); w,V=np.linalg.eigh(f['cov']); M=np.zeros((b.n,2,2)); r=resid(f['y'],f['ep'],b); v=np.stack([r[:b.n],r[b.n:]],1)
    for j in range(6):
        d=V[:,j]*np.sqrt(max(w[j],0))*.3; q=-(resid(f['y']+d,f['ep'],b)-resid(f['y']-d,f['ep'],b))/.6; x=np.stack([q[:b.n],q[b.n:]],1); M+=x[:,:,None]*x[:,None,:]
    x2=[float(v[i]@np.linalg.solve(M[i]+np.eye(2)*9,v[i])) for i in range(b.n)]; out[k]=dict(fitted=a.n,predicted=b.n,max_sep=float(np.hypot(*v.T).max()),max_long_axis=float(np.sqrt(np.linalg.eigvalsh(M)[:,1]).max()),max_x2=max(x2),conv=f['conv']); print(k,out[k])
json.dump(out,open(HERE+'/ellipse_test.json','w'),indent=0)

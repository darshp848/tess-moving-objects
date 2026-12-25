import os,sys; sys.path.insert(0,os.environ['P4']+'/code'); os.environ['SPLITS_CACHE']=os.environ['SS']+'/work'
import numpy as np, splits as S, run_splits as R
P=R.read(os.environ['SS']+'/report-5/assistant/report/mpc-a36/TMOA36.psv'); s=R.make(P); S.analyse(s); p=s.best[0]; x,v=s.state(p)
for i,q in enumerate(P):
    X=S.propagate(x,v,s.k0,s.jd[i:i+1],S.PT,S.PP,S.MASS)[0,:3]; sun=S.K[0,10].compute(s.jd[i])/S.AU; a,b=X-s.obs[i],X-sun; r,d=np.linalg.norm(b),np.linalg.norm(a); al=np.degrees(np.arccos(a@b/r/d)); print(q['obsTime'][:16],q['obsSubID'],'r %.2f d %.2f ph %.2f 5logrd %.3f + .1ph %.3f'%(r,d,al,5*np.log10(r*d),5*np.log10(r*d)+.1*al))

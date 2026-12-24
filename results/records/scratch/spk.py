import sys,pickle,numpy as np; sys.path[:0]=['/home/user/tess-moving-objects','/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/tools/b']
from search import orbit,known
import json
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'j4b.pkl','rb')); T0=2457000+P['t0']; O=orbit.Orbits(P['bary'],P['jd'],T0-7000,T0+2500,h=4.); el=P['el']; good=(el['e']<.6); pro=(el['i']<90)
print('e<0.6 share',good.mean(),'of it retrograde',(good&~pro).sum()/good.sum())
for d in (-6500,-5500,-4600,-3650,-2900,-2200,-1500,-730,-365,-180,-120,-90,-60,-32,32,60,90,120,180,365,730,1460,2190):
    jd=T0+d; ob=known.eph()[0,3].compute(jd)/known.AU; u,dd,_=O.seen(jd,ob); ra,de=known.unit2sky(u); s=lambda m: '%.2fx%.2f'%tuple(60*v for v in orbit.region(u[:,m]))
    print(d,'RA %.3f Dec %.3f'%(np.median(ra),np.median(de)),'95%% length x width arcmin: all %s, e<0.6 prograde %s, e<0.6 retrograde %s'%(s(pro|True),s(good&pro),s(good&~pro) if (good&~pro).sum()>20 else '-'))
from scipy.interpolate import CubicSpline
q=known.horizons('2010 WD81',False,P['t0']-1,P['t0']+1); print('2026 EX176 from TESS at the peak time',None if q is None else q[:,0], q[3].mean() if q is not None else '')

import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'p3.pkl','rb')); T0=2457000+P['t0']; O=orbit.Orbits(P['bary'],P['jd'],T0-10,T0+130); e=P['el']; m=e['e']<.6
for d in (79.28,80.3,84.27,102.3,107.3,111.3):
    jd=T0+d; ob=known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU; ra,de=known.unit2sky(O.seen(jd,ob)[0]); f=lambda v:np.percentile(v,[1,50,99]).round(4)
    print(d,'all',f(ra),f(de),'e<.6 pro',f(ra[m&(e['i']<90)]),f(de[m&(e['i']<90)]),'ret',f(ra[m&(e['i']>90)]),f(de[m&(e['i']>90)]))

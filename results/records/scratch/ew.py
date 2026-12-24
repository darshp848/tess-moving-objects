import sys,pickle,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'peak.pkl','rb'))
t=2456720.5  # 2014-03-04
q=dict(format='text',COMMAND="'DES=2014 EW144;'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER="'500@399'",START_TIME="'2014-02-25'",STOP_TIME="'2014-03-15'",STEP_SIZE="'3d'",QUANTITIES="'1,3,9,19,20'",CSV_FORMAT="'YES'",ANG_FORMAT="'DEG'")
print(known.get(known.HZ,q).text.split('$$SOE')[1].split('$$EOE')[0])
O=orbit.Orbits(P['bary'],P['jd'],t-10,t+10); ob=known.eph()[0,3].compute(t)/known.AU
u,d,r=O.seen(t,ob); ra,dec=known.unit2sky(u); print('cloud 2014-03-04 ra',np.percentile(ra,[0,2.5,50,97.5,100]),'dec',np.percentile(dec,[0,2.5,50,97.5,100]),'r',np.percentile(r,[2.5,50,97.5]),orbit.region(u))

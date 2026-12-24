import sys,pickle,numpy as np; S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad'; sys.path[:0]=['/home/user/tess-moving-objects',S+'/tools/b']
from search import orbit; import archives as A; from collections import Counter
h,P=pickle.load(open(S+'/p3.pkl','rb')); el=P['el']; mj0=2457000+P['t0']-2400000.5
j=np.where((el['e']<.4)&(el['i']<90))[0][0]; b=P
e=A.state_to_elements(b['helio'][j,:3],b['helio'][j,3:],b['jd'][j]-2400000.5); print(e)
for d in (45,400,1500):
    try: r=A.exposures(e,mj0-d,mj0+d); print(d,Counter(x['archive'] for x in r),[round(x['mjd']-mj0) for x in r if x['archive']=='ztf'][::20])
    except Exception as x: print(d,type(x).__name__,str(x)[:200])

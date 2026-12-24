"""Does the Legacy Surveys north viewer hold the N1 path? One request per 10 days, HTTP code and exposures within 5 days. probe.py ORBIT.json"""
from lib import *; import re
x,c,ep=load(sys.argv[1]); g=np.arange(58341.4,58560,1.); r,d=sky(x[None],ep,g,None,8.)
def one(i):
    q=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=f'{r[i,0]:.4f}',dec=f'{d[i,0]:.4f}',layer='ls-dr9-north'),timeout=(15,60),headers=UA); L=sorted(set(re.findall(r'(ksb_\d{6}_\d{6}|k4m_\d{6}_\d{6})',q.text))); m=[Time(f'20{v[4:6]}-{v[6:8]}-{v[8:10]}T{v[11:13]}:{v[13:15]}:{v[15:17]}').mjd for v in L]; return g[i],round(r[i,0],2),round(d[i,0],2),q.status_code,len(L),[v for v,t in zip(L,m) if abs(t-g[i])<=.7]
with ThreadPoolExecutor(3) as p: R_=list(p.map(one,range(len(g))))
import collections; print('answers',collections.Counter(q[3] for q in R_)); [print(q) for q in R_ if q[3]==200]

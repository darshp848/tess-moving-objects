import sys; sys.argv=['x','jf.npy']
from pred import *; import requests,re,time; from concurrent.futures import ThreadPoolExecutor
G=np.arange(-2000,1300,4.); s=sky(f[:60],[obs(J0-2400000.5+d,'geo') for d in G],6.); print('1 sigma arcsec at -2000,-1500,-1000,-500,900:',[round(float(np.hypot(s[k,0].std()*np.cos(np.radians(s[k,1].mean())),s[k,1].std())*3600),1) for k in (0,125,250,375,725)])
def one(k):
    for i in range(4):
        try: t=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=round(float(np.median(s[k,0])),5),dec=round(float(np.median(s[k,1])),5),layer='ls-dr10'),timeout=60).text; break
        except requests.RequestException: t=''; time.sleep(2)
    o=[]
    for a,b in re.findall(r'(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6}_\w+)',t):
        q=b[4:]; m=Time(f'20{q[:2]}-{q[2:4]}-{q[4:6]} {q[7:9]}:{q[9:11]}:{q[11:13]}').mjd+2400000.5-J0
        if abs(m-G[k])<=6: o.append((round(m,3),a,b))
    return o
S_=set()
with ThreadPoolExecutor(6) as ex:
    for o in ex.map(one,range(len(G))): S_|=set(o)
for r in sorted(S_): print(r)
json.dump(sorted(S_),open('old.json','w'))

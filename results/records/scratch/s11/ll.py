from env import *
import re
from search import followup as f
from concurrent.futures import ThreadPoolExecutor
h,S=pickle.load(open(SC/'orbit_g2.pkl','rb')); C=f.Cloud(S,800,-2400,2300,h=4.); mj0=C.T0-2400000.5; days=[d for d in np.arange(-2300,2250,8)]; pos=[(d,*C.middle(mj0+d)) for d in days]; print('region arcsec by day',[(round(p[0]),round(p[3]*60)) for p in pos[::45]],flush=True)
seen={}
def one(p):
    key=(round(p[1],2),round(p[2],2))
    try: t=known.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{p[1]:.5f}',dec=f'{p[2]:.5f}',layer='ls-dr10'),tries=2,timeout=60).text
    except Exception: return p,None
    return p,re.findall(r'/viewer/ccd/ls-dr10/([\w-]+)\.xhtml.*?>decam (\w) .*?, ([\d.]+) sec.*?(c4d_\d{6}_\d{6}).*?MJD ([\d.]+)',t,re.S)
out={}; bad=[]
with ThreadPoolExecutor(4) as ex:
    for p,L in ex.map(one,pos):
        if L is None: bad.append(p[0]); continue
        for ch,b,e,r,m in L:
            if abs(float(m)-mj0-p[0])<=12: out[r]=(ch,b,float(e),float(m)+float(e)/2/86400)
print('no answer',len(bad)); R=[]
for r,(ch,b,e,m) in sorted(out.items(),key=lambda q:q[1][3]):
    ra,de,L,W=C.middle(m,'decam')
    try: on=[x for x in f.legacy_at(ra,de) if x[1]==r]
    except Exception: on=[]
    if not on: continue
    print(r,b,e,'day',round(m-mj0),'RA',round(ra,4),round(de,4),'region arcsec',round(L*60),round(W*60,1),on[0][0],flush=True); R.append(dict(ref=r,band=b,exp=e,mjd=m,ra=ra,de=de,L=L*60,W=W*60))
json.dump(R,open(SC/'dec_all.json','w'))

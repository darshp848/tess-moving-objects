"""DECam exposures on the S2 source's path (rule R2): Legacy Surveys viewer exposure lists at predicted places."""
import sys,re,json,time,requests,numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
import eph
from ztf import Orbit
R='/home/user/tess-moving-objects/review/s2/'
F=json.load(open(R+'tess_family.json')); T0=F['T0']; fam={round(x['vr'],2):x['p'] for x in F['family'] if 'dfix' not in x}
ja,jb=Time('2018-07-20').jd,Time('2018-11-20').jd; S=eph.Sys(ja-10,jb+10)
CTIO=(-70.8065,-30.1690,2207.)
O={k:Orbit(fam[k],T0,ja,jb,S) for k in (-0.05,-0.3,0.3)}
jd=np.arange(ja,jb,0.25); ra,dec,_=O[-0.05].ground(jd,CTIO)
UA={'User-Agent':'astro-research-client/1.0'}
def q(i):
    out=[]
    for layer in ('ls-dr10','ls-dr11'):
        for k in range(3):
            try:
                g=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=f'{ra[i]:.5f}',dec=f'{dec[i]:.5f}',layer=layer),headers=UA,timeout=60)
                if g.status_code==200: break
            except Exception: pass
            time.sleep(3)
        else: continue
        rows=re.findall(r'/viewer/ccd/'+layer+r'/(decam-\d+-\w+)\.xhtml[^>]*>([^<]*)</a>,\s*([\d.]+) sec \(x,y ~ (\d+),(\d+)\).*?\((decam/[^ ]*?(c4d_\d{6}_\d{6})[^ ]*) \[(\d+)\]\)',g.text,re.S)
        for r in set(rows):
            d,t=r[6].split('_')[1:3]; tj=Time(f'20{d[:2]}-{d[2:4]}-{d[4:6]}T{t[:2]}:{t[2:4]}:{t[4:6]}').jd
            if abs(tj-jd[i])<0.2: out.append((layer,)+r+(tj,))
    return out
with ThreadPoolExecutor(4) as ex: res=list(ex.map(q,range(len(jd))))
hits=sorted({h for r in res for h in r},key=lambda h:h[-1]); print(len(jd),'places asked;',len(hits),'chip-exposures near in time')
out=[]
for h in hits:
    tj=h[-1]+float(h[3])/2/86400; a,d,_=O[-0.05].ground(np.array([tj]),CTIO); sp=[]
    for k in (-0.3,0.3):
        a2,d2,_=O[k].ground(np.array([tj]),CTIO); sp.append(np.hypot((a2[0]-a[0])*np.cos(np.radians(d[0]))*3600,(d2[0]-d[0])*3600))
    print(h[0],h[1],h[2].strip()[:40],h[3],'s xy',h[4],h[5],h[7],'days from mid %.1f'%(tj-2458367.82),'pred %.5f %.5f'%(a[0],d[0]),'family spread %.0f"'%max(sp))
    out.append(dict(layer=h[0],ccd=h[1],label=h[2].strip(),exptime=float(h[3]),x=int(h[4]),y=int(h[5]),name=h[7],jd_mid_name=tj,ra=a[0],dec=d[0],spread=max(sp)))
json.dump(out,open(R+'decam_list.json','w'),indent=1)

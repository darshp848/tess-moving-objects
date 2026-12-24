"""Legacy DR11 viewer: exposures on the path at the times of all DECam exposures listed by SSOIS, plus 1-day steps 2019 to 2025."""
from fit6 import *; import json,re,archives as A; from concurrent.futures import ThreadPoolExecutor
z=np.load(orb.W+'fit3.npz'); R=[r for r in json.load(open(orb.W+'ssois_all.json')) if r['archive']=='decam' and r['mjd']>56300]
def lst(ra,de):
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr11')).text; out=[]
    for m in re.finditer(r'CCD\s*<a[^>]*?/viewer/ccd/(ls-dr11[\w-]*)/(\w+-\d+-\w+)\.xhtml.*?observed\s+([\d-]+)\s*@\s*([\d:.]+).*?MJD\s*([\d.]+)',t,re.S):
        tx=re.sub('<[^>]*>',' ',m.group(0)); b=re.search(r'(?:decam|mosaic|90prime)\s+(\w+)\s+\d+',tx); k=re.search(r'c4d_\d{6}_\d{6}',m.group(0)); out.append((m.group(2),k.group(0) if k else '?',b.group(1) if b else '?',float(m.group(5)),float((re.search(r'([\d.]+)\s*sec',tx) or [0,0])[1])))
    return out
if __name__=='__main__':
    print(lst(38.936,-.0952)[:3]); T=np.concatenate([[r['mjd'] for r in R],np.concatenate([np.arange(orb.Time(f'{y}-07-05').mjd,orb.Time(f'{y+1}-02-25').mjd,1.) for y in range(2018,2026)])]); T=np.unique(T)
    s=orb.sky(z['p'][None],[orb.obs(t,'decam') for t in T])[:,:,0]; c={}
    def g(a):
        try: return a[0],lst(a[1],a[2])
        except Exception as e: return a[0],None
    bad=0
    with ThreadPoolExecutor(5) as ex:
        for t,L in ex.map(g,[(t,*q) for t,q in zip(T,s)]):
            if L is None: bad+=1; continue
            for l in L:
                if abs(l[3]-t)<1.6: c[l[1]]=l
    print('queries',len(T),'failed',bad,'near',len(c)); ks=sorted(c); out=[]
    for k,o in zip(ks,pr(z['p'],z['C'],[c[k][3]+c[k][4]/2/86400 for k in ks])):
        h=[q for q in (g((0,o[0],o[1]))[1] or []) if q[1]==k]
        if h: v=o[2]; out.append(dict(image=k,band=c[k][2],mjd=c[k][3]+c[k][4]/2/86400,exp=c[k][4],chip=h[0][0],ra=o[0],dec=o[1],cov=[v[0,0],v[0,1],v[1,1]])); print(k,c[k][2],c[k][4],'%.5f'%c[k][3],h[0][0],'%.6f %.6f'%o[:2],'sd %.2f %.2f'%(v[0,0]**.5,v[1,1]**.5),flush=True)
    json.dump(out,open(orb.W+'dr11.json','w'))

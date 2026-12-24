import sys,pickle,json,os,time,numpy as np,requests; sys.path.insert(0,'/home/user/tess-moving-objects')
from concurrent.futures import ThreadPoolExecutor
from search import orbit,known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'p3.pkl','rb')); T0=2457000+P['t0']; O=orbit.Orbits(P['bary'],P['jd'],T0-10,T0+130)
R=json.load(open(S+'p3_cadc.json')); ids=sorted({(o[2],o[5],float(o[6])) for o in R if 70<o[5]<115}); print(len(ids),flush=True)
def one(a):
    i,d,ex=a; fn=S+f'cfht/{i}.fits'
    if os.path.exists(fn): return i,os.path.getsize(fn),'have'
    jd=T0+d; ob=known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU; ra,de=known.unit2sky(O.seen(jd,ob)[0]); c=np.cos(np.radians(23)); x=(ra-np.median(ra))*c; y=de-np.median(de)
    U=np.linalg.svd(np.c_[x-x.mean(),y-y.mean()],full_matrices=False)[2]; L,W=(np.c_[x,y]@U.T).T; m=60/3600; l0,l1=L.min()-m,L.max()+m; w0,w1=W.min()-m,W.max()+m
    q=np.array([[l0,w0],[l1,w0],[l1,w1],[l0,w1]])@U; ang=np.arctan2(*(q-q.mean(0)).T[::-1]); q=q[np.argsort(-ang)]
    poly=' '.join(f'{np.median(ra)+a_/c:.5f} {np.median(de)+b_:.5f}' for a_,b_ in q)
    for k in range(4):
        try:
            r=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',params=dict(ID=f'cadc:CFHT/{i}p.fits.fz',POLYGON=poly),timeout=(10,150))
            if r.ok: open(fn,'wb').write(r.content); return i,len(r.content),'ok'
            e=f'{r.status_code} {r.text[:80]}'
        except requests.RequestException as x: e=type(x).__name__
        time.sleep(3)
    return i,0,e
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(one,ids): print(*r,flush=True)

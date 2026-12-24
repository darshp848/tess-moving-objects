"""as fields arrive: choose asteroids, fetch chips, Gaia and the DR10 catalogue near each place"""
import json,os,time,sys,requests; sys.path.insert(0,'/home/user/tess-moving-objects/bench/positions'); import choose,outside as o
from astropy.wcs import WCS; from astropy.io import fits; import numpy as np
from concurrent.futures import ThreadPoolExecutor
E=json.load(open('exp.json')); T0=time.time()
def ls(a):
    f=f"cat/ls_{a['exp']}_{a['num']}.fits"; c=np.cos(np.radians(a['dec'])); r=.003
    for k in range(4):
        if os.path.exists(f): return 'ok'
        try:
            q=requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo='%.5f'%(a['ra']-r/c),rahi='%.5f'%(a['ra']+r/c),declo='%.5f'%(a['dec']-r),dechi='%.5f'%(a['dec']+r)),headers=o.UA,timeout=60)
            if q.status_code==200 and q.content[:6]==b'SIMPLE': open(f,'wb').write(q.content); return 'ok'
        except Exception: pass
        time.sleep(6*(k+1))
    return 'FAIL'
def do(e):
    r=choose.one(e); J=json.load(open(f"hz/{e['exp']}.json")); n=0; msg=[]
    for a in J['got']:
        im=f"{e['exp']}-{a['ccd']}"
        try:
            for k in('image','dq','iv'): o.fetch(im,k,'.')
            o.gaia(round(a['ra'],4),round(a['dec'],4),'.'); a['ls']=ls(a); w=WCS(fits.getheader(f'img/decam-{im}_image.fits',1)); x,y=w.all_world2pix(a['ra'],a['dec'],0); a.update(px=float(x),py=float(y),edge=float(min(x,y,2045-x,4093-y))); n+=1
        except Exception as x: a['fail']=repr(x)[:200]; msg.append(a['fail'])
    json.dump(J,open(f"hz/{e['exp']}.json",'w'),indent=1); open(f"hz/{e['exp']}.ok",'w').write('1'); return (*r,n,msg,[round(a.get('edge',-1)) for a in J['got']])
while time.time()-T0<3600:
    todo=[e for e in E if os.path.exists(f"id/{e['exp']}.json") and not os.path.exists(f"hz/{e['exp']}.ok")]
    if not todo and all(os.path.exists(f"hz/{e['exp']}.ok") for e in E): break
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(do,todo[:2]): print(time.strftime('%H:%M:%S'),*r,flush=True)
    if not todo: time.sleep(5)
print('DONE')

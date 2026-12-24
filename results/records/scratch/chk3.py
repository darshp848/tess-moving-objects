import sys,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search.known import *
for s,c,d in((19,1,4),(19,1,2)):
    w=wcs_of(field(s,c,d)); T=mids()[s]; ra,dec=w.all_pix2world(1023.5,1023.5,0)
    t0=time.time()
    try: r=get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',{'-ep':T-69.184/86400,'-ra':float(ra),'-dec':float(dec),'-rd':1.2,'-mime':'text','-output':'basic','-loc':'C57','-filter':0,'-objFilter':111},tries=3,timeout=150)
    except Exception as e: print('skybot failed',e); continue
    L=[[a.strip() for a in l.split('|')] for l in r.text.split('\n') if l.count('|')>5 and not l.startswith('#')]
    if not L: print(r.text[:500]); continue
    hms=lambda q,k:(lambda v:(-1 if q.strip()[0]=='-' else 1)*(abs(v[0])+v[1]/60+v[2]/3600)*k)([float(a) for a in q.split()])
    print(L[0],len(L),time.time()-t0)
    S=states(s); o=load_orbits(); ix={a:i for i,a in enumerate(o['desig'])}; O=tess(s)(T-2457000)
    K={z['desig'] for z in load_known(s,c,d)}; miss=[];off=[]
    for a in L:
        V=float(a[5]) if a[5] else 99
        key=a[0] if a[0] in ix else a[1]
        if key not in ix:
            if V<21: miss.append((a[:6],'not in orbits'))
            continue
        i=ix[key]; p=S[:3,i].astype(float);v=S[3:,i].astype(float); lt=0
        for _ in range(3): D=p-v*lt-O; lt=np.linalg.norm(D)/CLIGHT
        u=D/np.linalg.norm(D); e=np.arccos(min(1,u@sky2unit(hms(a[2],15),hms(a[3],1))))*206265
        if V<21 and float(a[6])<5: off.append(e)
        if V<20.5 and key not in K: miss.append((a[:7],'not in list'))
    print('SkyBoT V<21, err<5":',len(off),'offset arcsec median/90/max',np.percentile(off,[50,90,100]),'missing',len(miss),miss[:8])

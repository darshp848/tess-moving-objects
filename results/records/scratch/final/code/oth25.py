import json,requests,gzip,os,time,numpy as np; from concurrent.futures import ThreadPoolExecutor; from tap import H; import measB as B; import edge25 as E; D=B.D
S=json.load(open(D+'dat/other25.json'))
def g(a):
    k,t,l=a; f=D+f'img/{k}_{t}.fits'
    for n in range(4):
        if os.path.exists(f): return
        try: r=requests.get(f"https://www.legacysurvey.org/viewer/{'image' if k=='im' else k}-data/{l}/decam-{t}",headers=H,timeout=(15,150)); r.raise_for_status(); open(f,'wb').write(r.content)
        except Exception as e: print(t,k,repr(e)[:80]); time.sleep(4)
with ThreadPoolExecutor(4) as ex: list(ex.map(g,[(k,t,v[3]) for t,v in S.items() for k in('im','dq','iv')]))
ra,de=[(json.load(open(D+'dat/A.json'))['250601_032153'][q]+json.load(open(D+'dat/B.json'))['250601_032153'][q])/2 for q in('ra','dec')]; out=[]
for t,v in S.items():
    try:
        F=B.Frame(t); P,o,sn,*_=B.build(F); x,y=map(float,F.w.all_world2pix(ra,de,0)); b=-9
        for dx in np.arange(-2,2.01,.25):
            for dy in np.arange(-2,2.01,.25):
                if np.hypot(dx,dy)<=.5/.263: z=E.fixed(x+dx,y+dy,F,P); b=max(b,z[0]/z[1])
        z=E.fixed(x,y,F,P); q=dict(image=v[2],chip=t,filter=v[0],exptime=v[1],snr_at_place=round(z[0]/z[1],1),snr_max_within_0p5arcsec=round(b,1)); out.append(q); print(q,flush=True)
    except Exception as e: print(t,'not measured',repr(e)[:100])
json.dump(out,open(D+'dat/oth25.json','w'),default=float)
for t in S:
    for k in('im','dq','iv'): 
        if os.path.exists(D+f'img/{k}_{t}.fits'): os.remove(D+f'img/{k}_{t}.fits')

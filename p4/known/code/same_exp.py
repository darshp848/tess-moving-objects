"""Did others publish an object from the very images that hold P4? Rows of OrbitSift, 2611.38833, Giorgi, SkyDex and the OpenRSI table (if any) with a time inside the exposure (+-40 s) and within 2.2 deg of P4."""
import os,json,numpy as np,core,ours
S=os.environ['S']; P=json.load(open(S+'/known/pos2.json'))['A36']['positions']; out={}
for f in ('sift','rubin','giorgi','sky'):
    z=np.load(S+f'/known/work/{f}.npz'); nid=np.repeat(z['nid'],z['n']); u=core.unit(z['ra'],z['dec'])
    for p in P:
        j=ours.iso(p['utc_mid']); m=np.flatnonzero(abs(z['jd']-j)*86400<100+40); v=core.unit(p['ra_deg'],p['dec_deg']); s=np.degrees(np.linalg.norm(u[m]-v,axis=1))
        for i,d in zip(m,s):
            if d<2.2: out.setdefault(str(p['exp']),[]).append((f,str(z['names'][nid[i]]),round(float(d),3),round(float((z['jd'][i]-j)*86400))))
    n=sum(1 for p in P if (np.degrees(np.linalg.norm(u-core.unit(p['ra_deg'],p['dec_deg']),axis=1))<1.5).any()); print(f,'images with any row, any date, within 1.5 deg:',n,'of',len(P), 'nearest row any date deg',[round(float(np.degrees(np.linalg.norm(u-core.unit(p['ra_deg'],p['dec_deg']),axis=1)).min()),2) for p in P[:7]])
print(json.dumps(out,indent=0)); json.dump(out,open(S+'/known/work/same_exp.json','w'),indent=1)

import sys,json,numpy as np,re; sys.path[:0]=['/home/user/tess-moving-objects/mpc/code/a11','/home/user/tess-moving-objects/mpc/code']; import orb,fetch as f
o=json.load(open(orb.S+'wt/archive-hunt/results/archive/a11_orbit_all.json')); x=np.array(o['state']); t0=o['epoch']
H=json.load(open('hunt.json'));
try: H.update({k:v for k,v in json.load(open('hunt10.json')).items() if k not in H})
except Exception as e: print(e)
E=sorted(H.values(),key=lambda e:e['mjd']); m=np.array([e['mjd']+e['exptime']/172800 for e in E]); jd,P=orb.site(m); p=orb.places(x,jd,P,t0)[0]; seen=set(); hits={}
f.D=orb.S+'a11/l_'
for e,q in zip(E,p):
    L=f.list_exposures(q[0],q[1],('ls-dr11','ls-dr10'))
    for g in L:
        if abs(g['mjd']-e['mjd'])<1.3 or g['name'] in H: 
            if abs(g['mjd']-e['mjd'])<.3: hits.setdefault(g['name'],g)
    print(e['name'],e['filt'],'%.5f %.5f'%tuple(q[:2]),'ON' if any(g['name']==e['name'] for g in L) else 'off','near:',[ (g['name'],g['filt'],g['ccd'],g['x'],g['y'],g['exptime'],g['lay']) for g in L if abs(g['mjd']-e['mjd'])<.01],flush=True)
# exact test: place at its own time
G=list(hits.values()); jd,P=orb.site(np.array([g['mjd']+g['exptime']/172800 for g in G])); p=orb.places(x,jd,P,t0)[0]
R=[dict(g,ra=q[0],dec=q[1]) for g,q in zip(G,p) if any(z['name']==g['name'] for z in f.list_exposures(q[0],q[1],('ls-dr11','ls-dr10')))]; json.dump(R,open('hits.json','w'),indent=0); print('HITS'); [print(r['name'],r['filt'],r['id'],r['x'],r['y'],r['ra'],r['dec']) for r in sorted(R,key=lambda r:r['mjd'])]

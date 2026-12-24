import sys,pickle,numpy as np,csv,io,re,json; sys.path.insert(0,'/home/user/tess-moving-objects')
from concurrent.futures import ThreadPoolExecutor
from search import orbit,known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; w=sys.argv[1]; Y=float(sys.argv[2])
h,P=pickle.load(open(S+w+'.pkl','rb')); rng=np.random.default_rng(1); k=rng.choice(len(P['chain']),2000,replace=False); q=orbit.pack(P['frame'],P['chain'][k],P['chain_z'][k]); T0=2457000+P['t0']; W=Y*365.25; O=orbit.Orbits(q['bary'],q['jd'],T0-W-40,T0+W+40)
def cloud(jd): ob=known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU; return O.seen(jd,ob)[0]
def one(a):
    u=cloud(a+10); m=u.mean(1); m/=np.linalg.norm(m); r=np.rad2deg(np.arccos(np.clip(m@u,-1,1))).max()+1.2; ra,dec=known.unit2sky(m[:,None]); mj=a-2400000.5
    ext=max(np.rad2deg(np.arccos(np.clip(m@cloud(a+x)[:, ::20],-1,1))).max() for x in (0,20)); r=max(r,ext+.8)
    Q=f"SELECT o.collection,o.instrument_name,o.observationID,p.productID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.calibrationLevel,p.dataRelease,p.position_bounds FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{ra[0]:.4f},{dec[0]:.4f},{min(r,25):.3f}),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {mj} AND {mj+20} AND o.collection IN ('CFHT','CFHTMEGAPIPE','SUBARU','SUBARUCADC','DECAM','NOAO','OMM','GEMINI','PS1','CTIO') AND p.time_exposure>=20"
    try: t=known.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',dict(LANG='ADQL',FORMAT='csv',QUERY=Q),tries=3,timeout=90).text
    except Exception as e: return a,str(e)[:100]
    return a,list(csv.DictReader(io.StringIO(t)))
out=[]; bad=0; Aa=np.arange(T0-W,T0+W,20)
with ThreadPoolExecutor(4) as ex:
    for a,r in ex.map(one,Aa):
        if isinstance(r,str): bad+=1; e=r; continue
        for x in r:
            v=[float(z) for z in re.findall(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?',x['position_bounds'])]
            if len(v)<6: continue
            jd=float(x['time_bounds_lower'])+2400000.5; u=cloud(jd); p=np.array(v[:len(v)//2*2]).reshape(-1,2); p=p[np.isfinite(p).all(1)]
            c=known.sky2unit(p[:,0],p[:,1]); m=c.mean(1); m/=np.linalg.norm(m); e1=np.cross([0,0,1.],m); e1/=np.linalg.norm(e1); e2=np.cross(m,e1); pr=lambda s:np.c_[s.T@e1,s.T@e2]/np.maximum(s.T@m,.05)[:,None]
            from matplotlib.path import Path
            f=Path(pr(c)).contains_points(pr(u))&(u.T@m>.5)
            if f.mean()>0: out.append((x['collection'],x['instrument_name'],x['observationID'],x['productID'],x['energy_bandpassName'],round(jd-T0,2),x['time_exposure'],x['calibrationLevel'],x['dataRelease'][:10],round(float(f.mean()),3)))
print(w,'windows',len(Aa),'failed',bad, e if bad else ''); print('planes that hold part of the cloud',len(out)); json.dump(out,open(S+w+'_cadc.json','w'))
import collections
g=collections.defaultdict(list)
for o in out: g[o[2]].append(o)
for v in sorted(g.values(),key=lambda v:-max(o[9] for o in v))[:40]: print(v[0][0],v[0][1],v[0][2],sorted({o[3] for o in v}),v[0][4],'day',v[0][5],'exp',v[0][6],v[0][8],'share',max(o[9] for o in v))

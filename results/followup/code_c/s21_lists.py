"""s21_lists.py CLOUD MJD0 MJD1 STEP OUT: CADC planes and SSOIS exposures (DECam, CFHT, HSC, PS1, ...) that hold part of the cloud. Lists only."""
import s21_orb as orb,sys,re,json,csv,io,requests,time,numpy as np,archives as A; from matplotlib.path import Path; from concurrent.futures import ThreadPoolExecutor
P=np.load(orb.W+sys.argv[1]); C=P[::max(1,len(P)//400)]; a0,a1,st=map(float,sys.argv[2:5]); out=[]; fail=[]
def add(src,k,band,ex,m,polys,site,rel=''):
    s=orb.sky(C,[orb.obs(m,site)])[0]; f=max([Path(p).contains_points(s.T).mean() for p in polys]) if polys else np.nan
    if f==0: return
    md=np.median(s,1); out.append(dict(src=src,image=k,band=band,exptime=float(ex),mjd=float(m),share=float(f),ra=float(md[0]),dec=float(md[1]),sdE=float(s[0].std()*3600*np.cos(np.radians(md[1]))),sdN=float(s[1].std()*3600),release=rel))
def cadc(a):
    s=np.concatenate([orb.sky(C[::8],[orb.obs(t,'geo')])[0] for t in (a,a+st/2,a+st)],1); m=np.median(s,1); r=min(15,np.hypot((s[0]-m[0])*np.cos(np.radians(m[1])),s[1]-m[1]).max()+.1)
    Q=f"SELECT o.collection,o.instrument_name,o.observationID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.dataRelease,p.position_bounds FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{m[0]:.4f},{m[1]:.4f},{r:.2f}),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {a} AND {a+st} AND o.collection NOT IN ('TESS','MAST','HST','JCMT','NEOSSAT','FUSE','BLAST','IRIS','WISE','VLASS')"
    for _ in range(3):
        try:
            t=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',params=dict(LANG='ADQL',FORMAT='csv',QUERY=Q),timeout=(20,90))
            if t.ok: return a,list(csv.DictReader(io.StringIO(t.text)))
        except requests.RequestException: pass
        time.sleep(3)
    return a,None
seen=set()
with ThreadPoolExecutor(3) as ex:
    for a,K in ex.map(cadc,np.arange(a0,a1,st)):
        if K is None: fail.append(('cadc',a)); continue
        for x in K:
            if x['observationID'] in seen or not x['time_exposure'] or float(x['time_exposure'])<10: continue
            seen.add(x['observationID']); pp=[]
            for part in re.split(r'[A-Za-z]+',x['position_bounds'] or ''):
                v=[float(z) for z in re.findall(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?',part)]
                if len(v)>=6: pp.append(np.array(v[:len(v)//2*2]).reshape(-1,2))
            add('cadc-'+x['collection']+' '+x['instrument_name'],x['observationID'],x['energy_bandpassName'],x['time_exposure'],float(x['time_bounds_lower'])+float(x['time_exposure'])/172800,pp,'cfht',x['dataRelease'][:10])
def ss(p):
    s=orb.state(p); i=int(round(orb.T0-orb.TG[0])); return A.exposures(A.state_to_elements(s[:3]-orb.PG[i,0],s[3:]-(orb.PG[i+1,0]-orb.PG[i-1,0])/2,orb.T0-2400000.5),a0,a1)
r=orb.els(C)['r']; got={}
with ThreadPoolExecutor(3) as ex:
    for f in [ex.submit(ss,C[int(np.argmin(abs(r-x)))]) for x in np.percentile(r,[10,50,90])]:
        try: q=f.result(); print('ssois',len(q))
        except Exception as x: fail.append(('ssois',repr(x)[:150])); continue
        for y in q: got.setdefault((y['archive'],y['image']),y)
for y in got.values():
    if y['archive']!='ztf': add('ssois-'+y['archive'],y['image'],y['filt'],y['exptime'],y['mjd'],None,'cfht')
print('failed',fail); out.sort(key=lambda o:o['mjd']); json.dump(out,open(orb.W+sys.argv[5],'w'))
for o in out: print(o['src'],o['image'][:40],o['band'][:8],'%.0f'%o['exptime'],orb.Time(o['mjd'],format='mjd').iso[:16],'share %.2f'%o['share'],'%.4f %.4f sd %.0f %.0f'%(o['ra'],o['dec'],o['sdE'],o['sdN']),o['release'])

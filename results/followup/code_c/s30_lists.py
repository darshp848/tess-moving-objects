"""Exposure lists near the path, day -100 to +130 of mid-sector. Lists and chip outlines only, no pixels."""
import s30_orb as orb,re,json,csv,io,requests,time,numpy as np,archives as A
from matplotlib.path import Path; from concurrent.futures import ThreadPoolExecutor
C=np.load(orb.W+'cloud.npy')[:500]; out=[]; fail=[]
def tap(url,Q,first,t=200):
    for k in range(4):
        try:
            r=requests.get(url,params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=Q,MAXREC=300000),timeout=(20,t))
            if r.ok and r.text.startswith(first): return list(csv.DictReader(io.StringIO(r.text)))
            e=r.text[:120]
        except requests.RequestException as x: e=repr(x)[:120]
        time.sleep(3)
    fail.append((url[8:35],Q[-60:],e)); return []
def on(s,polys):
    f=np.zeros(s.shape[1],bool)
    for p in polys: f|=Path(p).contains_points(s.T)
    return f
def add(src,k,band,exp,mj,prop,polys,site,extra=''):
    s=orb.sky(C,[orb.obs(mj,site)])[0]; f=on(s,polys).mean() if polys else np.nan
    if polys and f==0: return
    m=np.median(s,1); out.append(dict(src=src,image=k,band=band,exptime=exp,mjd=mj,day=mj-orb.T0+2400000.5,prop=prop,share=float(f),ra=float(m[0]),dec=float(m[1]),sdE=float(s[0].std()*3600),sdN=float(s[1].std()*3600),extra=extra))
ends=list(range(59030,59260,10))
# DECam, Data Lab table
for a in ends:
    s=orb.sky(C,[orb.obs(t,'decam') for t in (a,a+5,a+10)]); r0,r1,d0,d1=s[:,0].min()-.4,s[:,0].max()+.4,s[:,1].min()-.3,s[:,1].max()+.3
    g={}
    for x in tap('https://datalab.noirlab.edu/tap/sync',f"SELECT fileref,exptime,mjd_obs,propid,ra1,dec1,ra2,dec2,ra3,dec3,ra4,dec4 FROM ivoa_calibrated.calibrated_all WHERE s_ra BETWEEN {r0} AND {r1} AND s_dec BETWEEN {d0} AND {d1} AND mjd_obs BETWEEN {a} AND {a+10}",'fileref'):
        if '_oo' in x['fileref'] or '_oi' in x['fileref']: g.setdefault(x['fileref'][:17],{})[x['ra1'],x['dec1']]=x
    for k,cs in g.items(): x=next(iter(cs.values())); add('datalab',k,x['fileref'].split('_')[4],float(x['exptime']),float(x['mjd_obs'])+float(x['exptime'])/172800,x['propid'],[np.array([[float(y[f'ra{i}']),float(y[f'dec{i}'])] for i in (1,2,3,4)]) for y in cs.values()],'decam')
    print(a,len(g),len(out),flush=True)
# CADC
def cadc(a):
    s=orb.sky(C,[orb.obs(a+5,'geo')])[0]; m=np.median(s,1); r=min(8,np.abs(s-m[:,None]).max()+.8+2.2*(a<59145))
    return a,tap('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',f"SELECT o.collection,o.instrument_name,o.observationID,p.productID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.calibrationLevel,p.dataRelease,o.proposal_id,p.position_bounds FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{m[0]:.4f},{m[1]:.4f},{r:.2f}),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {a} AND {a+10} AND o.collection NOT IN ('TESS','MAST','HST','JCMT','NEOSSAT','FUSE','BLAST','IRIS','WISE')",'collection',90)
seen=set()
with ThreadPoolExecutor(3) as ex:
    for a,q in ex.map(cadc,ends):
        print('cadc',a,len(q),flush=True)
        for x in q:
            if x['observationID'] in seen or not x['time_exposure']: continue
            seen.add(x['observationID']); P=[]
            for part in re.split(r'[A-Za-z]+',x['position_bounds'] or ''):
                v=[float(z) for z in re.findall(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?',part)]
                if len(v)>=6: P.append(np.array(v[:len(v)//2*2]).reshape(-1,2))
            add('cadc-'+x['collection']+' '+x['instrument_name'],x['observationID'],x['energy_bandpassName'],float(x['time_exposure']),float(x['time_bounds_lower']),x['proposal_id'],P,'cfht',x['dataRelease'][:10])
# SSOIS along five orbits
def ss(k):
    p=C[k]; st=orb.state(p); i=int(round(orb.T0-orb.TG[0])); el=A.state_to_elements(st[:3]-orb.PG[i,0],st[3:]-(orb.PG[i+1,0]-orb.PG[i-1,0])/2,orb.T0-2400000.5-1/p[4]/A.C); return A.exposures(el,59030,59260)
r=orb.els(C)['r']; got={}
with ThreadPoolExecutor(3) as ex:
    for f in [ex.submit(ss,int(np.argmin(abs(r-x)))) for x in np.percentile(r,[10,50,90])]:
        try: q=f.result(); print('ssois',len(q))
        except Exception as x: fail.append(('ssois',repr(x)[:200])); continue
        for y in q: got.setdefault((y['archive'],y['image']),y)
for y in got.values():
    if y['archive']!='ztf': add('ssois-'+y['archive'],y['image'],y['filt'],y['exptime'],y['mjd'],'',None,'cfht')
# Legacy viewer
for a in np.arange(59034,59256,4.):
    s=orb.sky(C,[orb.obs(a,'decam')])[0]; j=[np.argsort(s[0])[int(q*499)] for q in ((.5,) if a<59160 and a>59085 else (.05,.3,.5,.7,.95))]
    for i in j:
        try: L=re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{s[0,i]:.5f}',dec=f'{s[1,i]:.5f}',layer='ls-dr10')).text)
        except Exception as x: fail.append(('viewer',a,repr(x)[:80])); continue
        for c,k in set(L):
            y=k[4:]; mj=orb.Time(f'20{y[:2]}-{y[2:4]}-{y[4:6]}T{y[7:9]}:{y[9:11]}:{y[11:13]}').mjd
            if abs(mj-a)<=3: out.append(dict(src='viewer',image=k,mjd=mj,day=mj-orb.T0+2400000.5,band=c,ra=float(s[0,i]),dec=float(s[1,i])))
json.dump(dict(rows=out,fail=fail),open(orb.W+'lists.json','w'),default=float)
print('FAILED',fail)
for x in sorted(out,key=lambda x:x['mjd']): print(x['src'],x['image'][:45],x['band'],x.get('exptime'),'day %.2f'%x['day'],x.get('prop'),'share %.2f'%x.get('share',np.nan),'%.4f %.4f'%(x['ra'],x['dec']),'sd %.0f %.0f'%(x.get('sdE',0),x.get('sdN',0)),x.get('extra',''))

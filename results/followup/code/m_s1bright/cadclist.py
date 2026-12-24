"""CADC lists for the predicted places (no pixels). cadclist.py CLOUD.npz MJD0 MJD1 STEP OUT.json"""
import sys,csv,io,re,json,requests,time; from orb import *; from concurrent.futures import ThreadPoolExecutor
X=np.load(sys.argv[1])['X'][:300]; a0,a1,st=map(float,sys.argv[2:5])
def one(a):
    ts=np.linspace(a,a+st,5); r,d=sky(X,ts,'geo'); r0,d0=np.median(r),np.median(d); sep=np.hypot((r-r0)*np.cos(np.radians(d0)),d-d0); rad=np.percentile(sep,99)+.02
    Q=f"SELECT o.collection,o.instrument_name,o.observationID,p.productID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.calibrationLevel,p.dataRelease,p.position_bounds FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{r0:.4f},{d0:.4f},{min(rad,20):.3f}),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {a} AND {a+st} AND p.time_exposure>=5"
    for k in range(4):
        try:
            t=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',params=dict(LANG='ADQL',FORMAT='csv',QUERY=Q),timeout=(10,120),headers={'User-Agent':'python-requests'})
            if t.ok: return a,rad,list(csv.DictReader(io.StringIO(t.text)))
            e=t.text[:200]
        except requests.RequestException as x: e=type(x).__name__
        time.sleep(2+2*k)
    return a,rad,e
out=[]
with ThreadPoolExecutor(3) as ex:
    for a,rad,L in ex.map(one,np.arange(a0,a1,st)):
        if isinstance(L,str): print('failed',a,L); continue
        for x in L:
            v=[float(z) for z in re.findall(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?',x['position_bounds'])]; q=np.array(v[:len(v)//2*2]).reshape(-1,2) if len(v)>5 else None
            mj=float(x['time_bounds_lower'])+float(x['time_exposure'])/172800; r,d=sky(X,[mj],'geo'); r0,d0=np.median(r),np.median(d); x['ra'],x['dec'],x['mid']=float(r0),float(d0),mj; f=1.
            if q is not None:
                from matplotlib.path import Path
                c=np.cos(np.radians(d0)); f=float(Path(np.c_[(q[:,0]-r0)*c,q[:,1]-d0]).contains_points(np.c_[((r-r0)*c).ravel(),(d-d0).ravel()]).mean())
            x['share']=f
            if f>0: out.append(x)
json.dump(out,open(sys.argv[5],'w')); seen=set()
for x in sorted(out,key=lambda x:x['mid']):
    k=(x['collection'],x['observationID']); 
    if k in seen: continue
    seen.add(k); print(round(x['mid'],3),x['collection'],x['instrument_name'],x['observationID'],x['energy_bandpassName'][:12],x['time_exposure'],x['calibrationLevel'],'share %.2f'%x['share'],round(x['ra'],4),round(x['dec'],4))
print(len(seen),'observations')

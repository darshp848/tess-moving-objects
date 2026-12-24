import sys; from orb import *
sys.path.insert(0,'/home/user/tess-moving-objects/tools/b'); import archives as A, csv,io,re
x=np.array([0,0,0,0,np.log(6.274),0]); x,Cv,*_=fit(TR,x,fix=[5]); np.save('x0.npy',x)
def geo(ds): 
    s=sky(x[None],[obs(J0-2400000.5+d,'geo') for d in ds],4.); return s[:,0,0],s[:,1,0]
mode=sys.argv[1]
if mode=='cadc':
    a,b=float(sys.argv[2]),float(sys.argv[3]); ds=np.arange(a,b,4.); ra,de=geo(ds+2); out=[]
    for d,r,e in zip(ds,ra,de):
        m=J0-2400000.5+d
        Q=f"SELECT o.collection,o.instrument_name,o.observationID,p.productID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.calibrationLevel FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{r:.4f},{e:.4f},0.35),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {m} AND {m+4} AND p.time_exposure>=10 AND o.collection IN ('CFHT','CFHTMEGAPIPE','SUBARU','SUBARUCADC','DECAM','NOAO','OMM','GEMINI','PS1','CTIO','DAO','UKIRT','HST','NEOSSAT','BLAST')"
        try: t=A.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',dict(LANG='ADQL',FORMAT='csv',QUERY=Q),timeout=100).text
        except Exception as ex: print(d,ex); continue
        q=list(csv.DictReader(io.StringIO(t))); out+=q
        for v in q: print(round(float(v['time_bounds_lower'])-J0+2400000.5,2),*list(v.values()),flush=True)
    json.dump(out,open('cadc_list.json','w'))
if mode=='ls':
    from concurrent.futures import ThreadPoolExecutor
    ds=np.arange(-120,150,5.); ra,de=geo(ds); seen={}
    def one(z):
        d,r,e=z; o=[]
        for lay in ('ls-dr10',):
            try: t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{r:.5f}',dec=f'{e:.5f}',layer=lay),timeout=90).text
            except Exception as ex: return z,str(ex)
            o+=re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6}\w*)',t)
        return z,o
    with ThreadPoolExecutor(4) as ex:
        for z,o in ex.map(one,zip(ds,ra,de)):
            if isinstance(o,str): print(z,o); continue
            y=[q for q in o if q[1][4:6] in('18','19')]; print(z[0],Time(J0+z[0],format='jd').iso[:10],round(z[1],3),round(z[2],3),len(o),y,flush=True)

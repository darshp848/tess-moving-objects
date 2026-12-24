from orb import *; sys.path.insert(0,'/home/user/tess-moving-objects/tools/b'); import archives as A, csv,io,collections
from concurrent.futures import ThreadPoolExecutor
x=np.load('jf_x.npy'); f=np.load('jf.npy')[:200]; O=orbits(x[None],J0-3400,J0+2800); d_=lambda m:Time(m,format='mjd').to_datetime().strftime('%Y %m %d')
def one(d):
    j=J0+d+50; s,sv=known.sun_state(j); e=A.state_to_elements(O.at(j)[:,0]-s[0],(O.at(j+.5)[:,0]-O.at(j-.5)[:,0])-sv[0],j-2400000.5)
    p=dict(lang='en',search='orbel',epoch=f"{e['epoch']+2400000.5:.5f}",a=f"{e['a']:.7f}",e=f"{e['e']:.7f}",i=f"{e['i']:.6f}",longi=f"{e['node']:.6f}",peri=f"{e['peri']:.6f}",anom=f"{e['M']:.6f}",epoch1=d_(j-2400000.5-50),epoch2=d_(j-2400000.5+50),eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    for k in range(4):
        try:
            t=A.get(A.SSOIS,p,timeout=100).text
            if t.startswith('Image'): return list(csv.DictReader(io.StringIO(t),delimiter='\t'))
        except Exception as ex: t=str(ex)
    print('fail',d,t[:80]); return []
R={}
with ThreadPoolExecutor(4) as ex:
    for L in ex.map(one,np.arange(-3380,2700,100.)):
        for r in L: R[(r['Telescope/Instrument'],r['Image'])]=r
L=sorted(R.values(),key=lambda r:float(r['MJD'])); json.dump(L,open('ssall.json','w')); c=collections.Counter(r['Telescope/Instrument'] for r in L); print(c); print(list(L[0].keys()))
for r in L:
    if r['Telescope/Instrument'] in('ZTF','WISE','NEOWISE') or 'WISE' in r['Telescope/Instrument']: continue
    print(d_(float(r['MJD'])),round(float(r['MJD']),4),r['Telescope/Instrument'],r['Image'][:46],r['Filter'][:10],r['Exptime'],r['Object_RA'][:9],r['Object_Dec'][:9])

import sys,collections; sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
import numpy as np,pickle,json
import archives as A
from search import followup as f, known
h,S=pickle.load(open('orbit4.pkl','rb')); from search import orbit; b=orbit.pack(S['frame'],S['best'],np.zeros(1)); X=b['helio'][0]; e=A.state_to_elements(X[:3],X[3:],b['jd'][0]-2400000.5); print(e); m0=S['t0']+56999.5; seen={}
for lo,hi in ((-3400,-1500),(-1500,-140),(-140,700),(700,2700)):
    try:
        for x in A.exposures(e,m0+lo,m0+hi): seen[x['archive'],x['image']]=x
    except Exception as q: print(lo,hi,str(q)[:80])
C=f.Cloud(S,800,-3420,2720); print(collections.Counter(k[0] for k in seen)); out=[]
for k,x in sorted(seen.items(),key=lambda q:q[1]['mjd']):
    if k[0] in('ztf','skymapper'): continue
    ra,de,L,W=C.middle(x['mjd'],'decam' if k[0]=='decam' else 'cfht'); print(k[0],k[1][:42],round(x['mjd']-m0,1),x['filt'],x['exptime'],'region arcmin',round(L,2),round(W,2),round(ra,4),round(de,4)); out.append(dict(x,L=L,W=W,cra=ra,cde=de))
json.dump(out,open('ssois4.json','w'))

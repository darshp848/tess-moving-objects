from orb import *
import archives as A, pickle
t=track(); D,P,el=cloud(t,1500,seed=1); pickle.dump((D.t0,P,el),open('../cloud.pkl','wb'))
# one orbit per distance bin -> elements for SSOIS
rows={}
from concurrent.futures import ThreadPoolExecutor
def elem(p):
    m0=D.t0; rho=1/p[4]; uu=p[0]*D.F[0]+p[1]*D.F[1]+D.F[2]; x=D.o0+rho*uu; v=rho*(p[2]*D.F[0]+p[3]*D.F[1])+rho*p[5]*uu
    k=int(round(D.t0-link.PT[0])); PP=link.PP; x=x-PP[k,0]; v=v-(PP[k+1,0]-PP[k-1,0])/2
    # state is at t0 minus light time
    return A.state_to_elements(x,v,D.t0-2400000.5-rho/173.14)
sel=[]
for lo,hi in ((4,5),(5,6.5),(6.5,8),(8,10),(10,12),(12,15)):
    m=np.where((el[:,0]>=lo)&(el[:,0]<hi)&(el[:,3]<.85))[0]; m=m[np.argsort(abs(P[m,5]/np.sqrt(P[m,4]**3)))]; sel.append(m[0]); 
c0=2458395.7-2400000.5
def job(i):
    try: return i,A.exposures(elem(P[i]),c0-45,c0+45)
    except Exception as e: return i,str(e)
with ThreadPoolExecutor(3) as ex:
    for i,r in ex.map(job,sel):
        print(el[i].round(2), r if isinstance(r,str) else len(r))
        if not isinstance(r,str):
            for x in r: rows.setdefault((x['archive'],x['image']),dict(x,n=0)); rows[x['archive'],x['image']]['n']+=1
R=sorted(rows.values(),key=lambda x:x['mjd']); s={}
for x in R:
    q=sky(D,P[::5],[x['mjd']+x['exptime']/2/86400],x['archive'])[:,0]; x.update(ra=float(np.median(q[:,0])),dec=float(np.median(q[:,1])),w=float(np.ptp(np.percentile(q[:,0],[2.5,97.5]))*3600))
json.dump(R,open('../exp.json','w'))
import collections; print(collections.Counter(x['archive'] for x in R))
for x in R:
    if x['archive']!='ztf': print(x['archive'],x['image'],round(x['mjd'],4),x['filt'],x['exptime'],round(x['ra'],4),round(x['dec'],4),round(x['w']),x['n'])
print([(x['image'][:30],round(x['mjd'],2),x['filt'],x['n']) for x in R if x['archive']=='ztf'])

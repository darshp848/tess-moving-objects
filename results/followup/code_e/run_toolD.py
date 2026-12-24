import sys,json,numpy as np
sys.path[:0]=['/root/work/dtool/tools/d','/home/user/tess-moving-objects/results/followup/code_e']
import nbody,cloud as c
from search import known
F=json.load(open('/home/user/tess-moving-objects/results/followup/predictions_e.json')); J=[]
for k,o in (('p1','p1obs4'),('p2','p2obs5'),('p3','p3obs3'),('p4','p4obs')):
    f=nbody.nfit(k,json.load(open('/root/work/fu13/%s.json'%o))); p=f['p'][None]; S=__import__('search.orbit',fromlist=['x']).pack(f['fr'],p,np.zeros(1))
    for s in ((13 if k!='p4' else 11),27,39):
        T=known.tess(s); m=known.mids()[s]-2457000; t=np.linspace(m-12,m+12,9); from search import orbit; O=orbit.Orbits(S['bary'],S['jd'],min(S['jd'][0],m+2456985)-3,max(S['jd'][0],m+2457015)+3); r=np.array([np.array(known.unit2sky(O.seen(a+2457000,T(a))[0]))[:,0] for a in t]); n=known.sky2unit(*r[4]); J.append(dict(id=f'{k} S{s}',btjd=(t+[T(a)@n/173.1446 for a in t]).tolist(),ra=r[:,0].tolist(),dec=r[:,1].tolist()))
json.dump(J,open('/root/work/fu13/tdin.json','w'))

"""Distance of named listed objects from P4 at the objects' own measured places."""
import sys,json,os,requests,numpy as np,core
from obs80 import jdn
o=json.load(open(os.environ['S']+'/known/o_new.json'))['A36']; X=np.array(o['state']); R={}
for n in sys.argv[1:]:
    t=requests.get('https://data.minorplanetcenter.net/api/get-obs',json={'desigs':[n],'output_format':['OBS80']},headers={'User-Agent':'research-client'},timeout=60).json()[0].get('OBS80') or ''; s=[]
    for l in t.splitlines():
        try: jd=jdn(int(l[15:19]),int(l[20:22]),int(float(l[23:32])))-.5+float(l[23:32])%1; ra=15*(float(l[32:34])+float(l[35:37])/60+float(l[38:44])/3600); de=(-1 if l[44]=='-' else 1)*(float(l[45:47])+float(l[48:50])/60+float(l[51:56])/3600)
        except ValueError: continue
        t_=core.utc2tdb(np.array([jd])); d=core.look(X,o['epoch'],t_,core.earth(t_),core.P,core.MASS)[0]; s.append(float(np.degrees(np.linalg.norm(d/np.linalg.norm(d)-core.unit(ra,de)))))
    R[n]=dict(positions=len(s),nearest_deg=round(min(s),2),farthest_deg=round(max(s),2)); print(n,R[n],flush=True)
json.dump(R,open(os.environ['S']+'/known/work/near_one.json','w'),indent=1)

"""Why SSOIS places differ from the cloud: compare at every row for one orbit."""
import sys,csv,io,pickle,numpy as np
sys.path[:0]=['/home/user/tess-moving-objects','/home/user/tess-moving-objects/tools/b']
from search import followup as f,orbit; import archives as A
D='/home/user/data/fu/s0011_1_2_fast_224_1538/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); el=S['el']; j=int(np.argsort(el['a'])[500]); q=dict(S,chain=S['p'][j:j+1],chain_z=S['z'][j:j+1]); C=f.Cloud(q,1,-420,420); m0=C.T0-2400000.5
a,ec=el['a'][j],el['e'][j]; X,V=S['helio'][j][:3],S['helio'][j][3:]; r=np.linalg.norm(X); es=(X@V)/np.sqrt(orbit.GM*a); E=np.arctan2(es,1-r/a); M=np.degrees(E-es)%360
p=dict(lang='en',search='orbel',epoch=f"{S['jd'][j]:.5f}",a=f'{a:.7f}',e=f'{ec:.7f}',i=f"{el['i'][j]:.6f}",longi=f"{el['node'][j]:.6f}",peri=f"{el['peri'][j]:.6f}",anom=f'{M:.6f}',epoch1='2019 01 01',epoch2='2019 08 20',eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
seen=set()
for x in csv.DictReader(io.StringIO(A.get(A.SSOIS,p,timeout=120).text),delimiter='\t'):
    t=float(x['MJD']); 
    if round(t,2) in seen: continue
    seen.add(round(t,2)); e,n=f.offsets(C.at(t,'decam'),float(x['Object_RA']),float(x['Object_Dec'])); print(x['Image'][:20],round(t-m0,2),'our place minus SSOIS E,N "',e.round(1),n.round(1),x['Object_RA'],x['Object_Dec'])
print('elements',a,ec,el['i'][j],'M',M,'jd',S['jd'][j])

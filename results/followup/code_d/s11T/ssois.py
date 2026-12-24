"""SSOIS lists (all telescopes) for allowed orbits spread through the cloud. Lists only."""
from common import *
C,S=cloud(300,-1500,2700,8.); m0=C.T0-2400000.5; el=S['el']; print(el.keys(),S['helio'].shape,len(el['a'])); rng=np.random.default_rng(1); i=el['i']; e=el['e']; ok=np.where((i<90)&(e<.6)&(e>.02))[0]; L={}
def one(j):
    a,ec=el['a'][j],e[j]; X,V=S['helio'][j][:3],S['helio'][j][3:]; r=np.linalg.norm(X); E=np.arctan2((X@V)/np.sqrt(orbit.GM*a),1-r/a); M=np.degrees(E-ec*np.sin(E))%360
    p=dict(lang='en',search='orbel',epoch=f"{S['jd'][j]:.5f}",a=f'{a:.7f}',e=f'{ec:.7f}',i=f'{i[j]:.6f}',longi=f"{el['node'][j]:.6f}",peri=f"{el['peri'][j]:.6f}",anom=f'{M:.6f}',epoch1='2018 11 01',epoch2='2019 11 15',eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    try: t=A.get(A.SSOIS,p,timeout=120).text
    except Exception as x: return j,str(x)[:200]
    return j,list(csv.DictReader(io.StringIO(t),delimiter='\t'))
with ThreadPoolExecutor(3) as p: R=list(p.map(one,rng.choice(ok,12)))
for j,q in R:
    if isinstance(q,str): print('fail',q); continue
    print('orbit r',np.linalg.norm(S['helio'][j][:3]).round(1),'rows',len(q))
    if q: x=q[len(q)//2]; E_,N_=f.offsets(C.at(float(x['MJD'])),float(x['Object_RA']),float(x['Object_Dec'])); print('   nearest orbit "',np.hypot(E_,N_).min().round(1))
    for x in q: L.setdefault((x['Telescope/Instrument'],x['Image'].split()[0]),dict(day=round(float(x['MJD'])-m0,2),filt=x['Filter'],exp=x['Exptime'],n=0))['n']+=1
for k,v in sorted(L.items(),key=lambda t:t[1]['day']): print(k,v)

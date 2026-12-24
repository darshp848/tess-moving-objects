# As lists.py, but with barycentric elements: SSOIS places from heliocentric elements were 225" off (offset of the Sun from the barycentre)
"""Rule 2, first step: lists only. Legacy Surveys viewer (DECam exposures at the predicted place), CADC SSOIS (all telescopes), NOIRLab archive list. No pixels, no catalog rows."""
import sys,json,pickle,csv,io,numpy as np
sys.path[:0]=['/home/user/tess-moving-objects','/home/user/tess-moving-objects/tools/b']
from search import followup as f,orbit; import archives as A; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
D='/home/user/data/fu/s0011_1_2_fast_224_1538/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,1500,-420,420); m0=C.T0-2400000.5
el=S['el']; o=np.argsort(el['a']); pick=[int(o[len(o)//2]),int(o[len(o)//20]),int(o[-len(o)//20])]; L={}
for j in pick:
    X,V=S['bary'][j][:3],S['bary'][j][3:]; el2=orbit.elements(X[None],V[None]); a,ec=el2['a'][0],el2['e'][0]; r=np.linalg.norm(X); E=np.arctan2((X@V)/np.sqrt(orbit.GM*a),1-r/a); M=np.degrees(E-(X@V)/np.sqrt(orbit.GM*a))%360
    p=dict(lang='en',search='orbel',epoch=f"{S['jd'][j]:.5f}",a=f'{a:.7f}',e=f'{ec:.7f}',i=f"{el2['i'][0]:.6f}",longi=f"{el2['node'][0]:.6f}",peri=f"{el2['peri'][0]:.6f}",anom=f'{M:.6f}',epoch1='2018 06 01',epoch2='2020 05 20',eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    try: s=A.get(A.SSOIS,p,timeout=120).text
    except Exception as x: print('SSOIS',str(x)[:200]); continue
    rows=list(csv.DictReader(io.StringIO(s),delimiter='\t')); print('orbit a %.1f e %.2f'%(a,ec),'rows',len(rows),s[:80] if not rows else '')
    if rows:
        x=min(rows,key=lambda x:abs(float(x['MJD'])-m0)); U=C.at(float(x['MJD'])); E_,N_=f.offsets(U,float(x['Object_RA']),float(x['Object_Dec'])); print('  check of place: nearest orbit',np.hypot(E_,N_).min().round(1),'arcsec')
    for x in rows: L.setdefault((x['Telescope/Instrument'],x['Image'].split()[0]),dict(day=round(float(x['MJD'])-m0,3),filt=x['Filter'],exp=x['Exptime'],n=0))['n']+=1
for k_,v in sorted(L.items(),key=lambda t:abs(t[1]['day'])): print(k_,v)
json.dump([[*k,v] for k,v in L.items()],open('ssois_bary.json','w'))
seen={}; hit={}
def one(d):
    ra,de,_,_=C.middle(m0+d)
    out=[]
    for lay in ('ls-dr10',):
        try: out+=f.legacy_at(ra,de,lay)
        except Exception as x: out=out or None
        if out is None: return d,None
    return d,out
with ThreadPoolExecutor(4) as p:
    R=list(p.map(one,np.r_[np.arange(-12,12.1,1.),np.arange(28,36.1,1.)]))
print('no answer',[d for d,q in R if q is None]); nights={}
for d,q in R:
    for c,ref in q or []:
        t=Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd-m0; nights[ref]=round(t,2)
        if abs(t-d)<.51: hit[ref]=(c,round(t,3))
print('viewer exposures at the path, all nights',len(nights),'within 60 d in time',sorted([v for v in nights.values() if abs(v)<60])); print('on the object',hit)

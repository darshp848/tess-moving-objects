"""Lists only: SSOIS (all telescopes) for a few allowed orbits, and the Legacy viewer at the exact place for every day within 65 days."""
import sys,json,pickle,csv,io,numpy as np
sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
from search import followup as f,orbit; import archives as A; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,1500,-420,420); m0=C.T0-2400000.5; k=1/ .01720209895
el=S['el']; i=el['i']; e=el['e']; pick=[int(np.where((i<90)&(e<.6))[0][0]),int(np.where((i<90)&(e>.8))[0][0]),int(np.where((i>90)&(e<.6))[0][0]),int(np.where((i>90)&(e>.8))[0][0])]; L={}
for j in pick:
    a,ec=el['a'][j],el['e'][j]; X,V=S['helio'][j][:3],S['helio'][j][3:]; r=np.linalg.norm(X); ecE=1-r/a; esE=(X@V)/np.sqrt(orbit.GM*a); E=np.arctan2(esE,ecE); M=np.degrees(E-esE)%360
    p=dict(lang='en',search='orbel',epoch=f"{S['jd'][j]:.5f}",a=f'{a:.7f}',e=f'{ec:.7f}',i=f'{i[j]:.6f}',longi=f"{el['node'][j]:.6f}",peri=f"{el['peri'][j]:.6f}",anom=f'{M:.6f}',epoch1='2018 09 20',epoch2='2019 05 20',eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    try: s=A.get(A.SSOIS,p,timeout=90).text
    except Exception as x: print('SSOIS',str(x)[:200]); continue
    rows=list(csv.DictReader(io.StringIO(s),delimiter='\t')); print('orbit a %.1f e %.2f i %.0f'%(a,ec,i[j]),'rows',len(rows),s[:80] if not rows else '')
    if rows:
        x=rows[len(rows)//2]; t=float(x['MJD']); ra,de=float(x['Object_RA']),float(x['Object_Dec']); U=C.at(t); E_,N_=f.offsets(U,ra,de); print('  check of place: nearest orbit',np.hypot(E_,N_).min().round(1),'arcsec')
    for x in rows: L.setdefault((x['Telescope/Instrument'],x['Image'].split()[0]),dict(day=round(float(x['MJD'])-m0,2),filt=x['Filter'],exp=x['Exptime'],n=0))['n']+=1
for k_,v in sorted(L.items(),key=lambda t:(t[0][0],t[1]['day'])):
    if 'ZTF' not in k_[0].upper(): print(k_,v)
def one(d):
    ra,de,_,_=C.middle(m0+d)
    for lay in ('ls-dr10',):
        try: return d,f.legacy_at(ra,de,lay)
        except Exception as x: return d,None
bad=[]; hit={}
with ThreadPoolExecutor(4) as p:
    for d,q in p.map(one,np.arange(-65,66,1.)):
        if q is None: bad.append(d); continue
        for c,ref in q:
            t=Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd-m0
            if abs(t-d)<1.2: hit[ref]=(c,t)
print('legacy every day: no answer',bad,'exposures',hit)

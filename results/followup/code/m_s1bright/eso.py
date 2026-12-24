"""ESO raw science frames of the wide cameras that hold the predicted place (metadata only)."""
import json; from orb import *; from fit2 import region; from tap import tap
X=np.load(D+'out/cloud2.npz')['X'][:300]; out=[]; HW=dict(OMEGACAM=.55,VIRCAM=.85,WFI=.28)
for a in np.arange(55500,61390,180.):
    g=np.arange(a,a+181,10.); r,d=sky(X[:1],g,'geo'); r=r[0]; d=d[0]
    if r.max()-r.min()>180: w=f"(ra>{r[r>180].min()-2} or ra<{r[r<180].max()+2})"
    else: w=f"ra between {r.min()-2} and {r.max()+2}"
    q=f"select instrument,dp_id,mjd_obs,exposure,filter_path,ra,dec,prog_id,object,dp_type,origfile from dbo.raw where instrument in ('OMEGACAM','VIRCAM','WFI') and dp_cat='SCIENCE' and mjd_obs between {a} and {a+180} and {w} and dec between {d.min()-1.2} and {d.max()+1.2}"
    L=tap(q,url='https://archive.eso.org/tap_obs/sync')
    if L is None: print('failed',a); continue
    if not L: continue
    mj=np.array([float(x['mjd_obs'])+float(x['exposure'] or 0)/172800 for x in L]); u,inv=np.unique(np.round(mj,3),return_inverse=True); r,d=sky(X[:1],u,'geo'); r=r[0][inv]; d=d[0][inv]; n=0
    for x,m,R_,D_ in zip(L,mj,r,d):
        dx=((float(x['ra'])-R_+180)%360-180)*np.cos(np.radians(D_)); dy=float(x['dec'])-D_; h=HW[x['instrument']]
        if abs(dx)<h and abs(dy)<h: x.update(mid=float(m),pra=float(R_),pdec=float(D_),dx=float(dx),dy=float(dy)); out.append(x); n+=1
    print(int(a),len(L),n,flush=True)
json.dump(out,open(D+'out/eso.json','w'),indent=0)
for x in out: print(x['dp_id'],x['exposure'],x['filter_path'],round(x['pra'],4),round(x['pdec'],4),'off %.2f %.2f'%(x['dx'],x['dy']),x['prog_id'],x['object'],x['dp_type'])

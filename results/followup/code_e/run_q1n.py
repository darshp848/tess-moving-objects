import sys,json;sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_e')
import numpy as np, nbody, pickle
from collections import Counter
from nsc import q
f=nbody.nfit('q1',json.load(open('/root/work/fu13/q1obs.json'))); t=58311.2295; (ra,de),=nbody.where(f,[t],400)[0]
print([ (r['exposure'],r['filter'],r['depth95'][:5],r['fwhm'][:4]) for r in q("SELECT exposure,filter,depth95,fwhm,mjd FROM nsc_dr2.exposure WHERE mjd BETWEEN 58311.227 AND 58311.232")])
m=q(f"SELECT id,ra,dec,mjd,deltamjd,ndet,ndetr,rmag,rerr,fwhm,class_star FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,334.131,-25.9417,0.14)"); pickle.dump(m,open('/root/work/fu13/q1n.pkl','wb'));print(len(m)); s=[x for x in m if abs(float(x['mjd'])-t)<.02 and float(x['deltamjd'] or 0)<.01]; print('only that night',len(s),Counter(x['ndet'] for x in s))
a,d=ra[0],de[0];c=np.cos(np.radians(d));X=np.array([(ra-a)*c,de-d])*3600;V=np.cov(X)+4*np.eye(2);iv=np.linalg.inv(V)
for x in s:
    v=np.array([(float(x['ra'])-a)*c,float(x['dec'])-d])*3600;h=v@iv@v
    if h<16: print('chi2 %.1f off %.1f %.1f'%(h,*v),{k:x[k] for k in('ndet','mjd','deltamjd','rmag','rerr','fwhm','class_star','ra','dec')})

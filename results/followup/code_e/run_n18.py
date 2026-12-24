import sys,json;sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_e')
import numpy as np, nbody, pickle
from nsc import q
f=nbody.nfit('p3',json.load(open('/root/work/fu13/p3obs3.json'))); T=[58321.1651,58322.1488,58322.3126]; P,_=nbody.where(f,T,400)
m=q("SELECT id,ra,dec,mjd,deltamjd,ndet,ndetg,ndetr,ndeti,ndetz,gmag,rmag,imag,zmag,gerr,rerr,ierr,zerr,fwhm,class_star FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,283.27,-39.266,0.11)"); pickle.dump(m,open('/root/work/fu13/n18.pkl','wb')); print(len(m))
from collections import Counter
print(Counter(round(float(x['mjd']),2) for x in m if x['ndet'] in '12' and 58300<float(x['mjd'])<58345).most_common(12))
for t,(ra,de) in zip(T,P):
    a,d=ra[0],de[0];c=np.cos(np.radians(d));X=np.array([(ra-a)*c,de-d])*3600;V=np.cov(X)+.25*np.eye(2);iv=np.linalg.inv(V);print(t,a,d,np.sqrt(np.linalg.eigvalsh(V)))
    for x in m:
        if abs(float(x['mjd'])-t)<.3 and float(x['deltamjd'] or 0)<.4:
            v=np.array([(float(x['ra'])-a)*c,float(x['dec'])-d])*3600;h=v@iv@v
            if h<12: print('   chi2 %.1f off %.1f %.1f'%(h,*v),{k:x[k] for k in('ndet','mjd','deltamjd','rmag','rerr','imag','ierr','fwhm','class_star','ra','dec')})

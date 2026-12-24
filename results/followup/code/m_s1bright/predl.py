import json; from orb import *; from fit2 import region; from astropy.time import Time
import sys
X=np.load(D+'out/'+sys.argv[1]+'.npz')['X']; J=[]
for z in json.load(open(D+'out/sm_all.json')):
    if z['image_type']=='main' and z['band'] in 'iz': J.append((float(z['mjd_obs'])+float(z['exptime'])/172800,'skymapper',z['unique_image_id'],z['band'],float(z['exptime'])))
for x in json.load(open(D+'out/ssois_all.json')):
    if x['archive']=='decam' and 57850<x['mjd']<59500: J.append((x['mjd']+x['exptime']/172800,'decam',x['image'][:17],x['filt'][:1],x['exptime']))
J.sort(key=lambda j:abs(j[0]-58350.5)); out=[]
for mj,s,i,b,ex in J:
    r0,d0,sd,pa,cv=region(X,mj,s); cv=cv*2.25+np.eye(2); w,v=np.linalg.eigh(cv); a=sky(X[:1],[mj+.5/24],s); ra,de=a[0][0,0],a[1][0,0]
    out.append(dict(mjd=mj,site=s,image=i,band=b,exp=ex,ra=r0,dec=d0,cov=cv.tolist())); print(f"{mj:.5f} {s:9s} {i} {b} {ex:.0f}s RA {r0:.5f} Dec {d0:.5f} 95% semi-axes {2.4477*w[0]**.5:.1f} x {2.4477*w[1]**.5:.1f} arcsec, long axis PA {np.degrees(np.arctan2(v[0,1],v[1,1]))%180:.0f}; motion {(ra-r0)*np.cos(np.radians(d0))*7200:.1f} {(de-d0)*7200:.1f} arcsec/h")
json.dump(out,open(D+'out/pred_'+sys.argv[1]+'.json','w'),indent=0)

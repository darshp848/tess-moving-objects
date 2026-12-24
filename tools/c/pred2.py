import sys,json,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c','/home/user/work']
import link;from from_peak import Small,convert;from search import known
F=Small('/home/user/work/lead/data/small/s0030_1_3','fast');r=json.load(open('/home/user/tess-moving-objects/results/part-c/s0030_1_3.json'))
h=min(r['peaks']['fwd'],key=lambda h:np.hypot(h['x']-793.7,h['y']-1341.5));t=convert(F,h)
# weight from worker E's S/N against distance, local noise 1.31
d0=np.array([5,6,7,8.5,10,12,14,17,20,30]);z0=np.array([8.05,9.57,10.64,11.81,13.32,13.87,13.68,13.08,12.43,10.89])/1.31
for s,c,d in((43,1,1),(43,2,4),(42,3,2),(42,3,3),(3,1,1),(3,1,2),(70,2,1),(70,3,2)):
    fd=known.field(s,c,d);w=known.wcs_of(fd);tm=(fd['t0']+fd['t1'])/2+2457000;e=(fd['t1']-fd['t0'])/2-1
    P,D=link.predict(t,[tm,tm-e,tm+e],n=6000)
    try: q=np.stack([w.all_world2pix(P[:,i],0,quiet=True) for i in range(3)],1)
    except Exception as x: print(s,c,d,x);continue
    from tess_stars2px import tess_stars2px_function_entry as f
    on=(q[:,0]>0).all(1)&(q[:,0]<2048).all(1);ce=w.all_pix2world([[1024,1024]],0)[0]
    on&=(link.unit(P[:,0,0],P[:,0,1])@link.unit(*ce))>np.cos(np.radians(12))
    W=np.exp((np.interp(D,d0,z0)**2-z0.max()**2)/2);full=(np.abs(q[:,1:]-1023.5)<1023.5).all(2).mean(1)
    print(s,c,d,'flat share',on.mean().round(2),'| weighted by the S/N against distance',(W*on).sum().__truediv__(W.sum()).round(2),'| weighted, distance',np.average(D,weights=W).round(1),flush=True)

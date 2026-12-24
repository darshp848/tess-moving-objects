import sys,json,numpy as np
src=open('/home/user/work/pred2.py').read().split("for s,c,d in(")[0].replace('s0030_1_3','s0036_1_4').replace('-793.7','-792.1').replace('-1341.5','-791.9');exec(src)
from search import orbit
d0=np.array([4,5,6,7,8.5,10,12,14,17,20,30,60]);z0=np.array([6.82,8.35,9.74,10.87,11.93,12.32,12.32,11.99,11.54,11.15,10.44,9.75])/1.26
for s,c,d in((63,1,1),(63,1,2),(90,2,3),(9,1,1),(10,1,3),(9,1,3)):
    try: fd=known.field(s,c,d)
    except Exception as e: print(s,e);continue
    w=known.wcs_of(fd);tm=(fd['t0']+fd['t1'])/2+2457000;P,D=link.predict(t,[tm],n=8000);W=np.exp((np.interp(D,d0,z0)**2-z0.max()**2)/2)
    q=w.all_world2pix(P[:,0],0,quiet=True);ce=w.all_pix2world([[1024,1024]],0)[0];on=(q>0).all(1)&(q<2048).all(1)&(link.unit(P[:,0,0],P[:,0,1])@link.unit(*ce)>np.cos(np.radians(12)))
    print(f'S{s} {c}-{d}','flat',on.mean().round(2),'weighted',((W*on).sum()/W.sum()).round(2),'n',len(P),'x',np.percentile(q[on,0],[2.5,97.5]).round() if on.sum()>20 else '','y',np.percentile(q[on,1],[2.5,97.5]).round() if on.sum()>20 else '',flush=True)

# box.py NAME MODE X Y SECTOR CAM CCD : region of allowed orbits on another CCD
import sys,json,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c']
import link;from from_peak import Small,convert;from search import known
n,m,x,y=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]);s,c,d=map(int,sys.argv[5:8])
F=Small(f'/home/user/work/lead/data/small/{n}',m);r=json.load(open(f'/home/user/tess-moving-objects/results/part-c/{n}{"" if m=="fast" else "_slow"}.json'))
h=min(r['peaks']['fwd'],key=lambda h:np.hypot(h['x']-x,h['y']-y));t=convert(F,h)
fd=known.field(s,c,d);w=known.wcs_of(fd);tm=(fd['t0']+fd['t1'])/2+2457000;e=(fd['t1']-fd['t0'])/2-1
rng=np.random.default_rng(1);PP=[];DD=[]
for i in range(80):          # track errors drawn at random
    u=json.loads(json.dumps(t,default=float));L=u['line'];cd=np.cos(np.radians(L['dec']))
    L['ra']+=rng.normal(0,L['sigma_pos'])/3600/cd;L['dec']+=rng.normal(0,L['sigma_pos'])/3600;L['rate_ra']+=rng.normal(0,L['sigma_rate']);L['rate_dec']+=rng.normal(0,L['sigma_rate'])
    a,b=link.predict(u,[tm,tm-e,tm+e],n=250,seed=i)
    if len(a): PP.append(a);DD.append(b)
P=np.concatenate(PP);D=np.concatenate(DD)
q=np.stack([w.all_world2pix(P[:,i],0,quiet=True) for i in range(3)],1);v=(q[:,2]-q[:,1])/(2*e);sp=np.hypot(*v.T)
on=(q[:,0]>0).all(1)&(q[:,0]<2048).all(1);print(len(P),'orbits,',round(on.mean(),3),'on the CCD at mid-sector BTJD',round(tm-2457000,2))
Q=q[on,0];a=np.percentile(Q,[.5,2.5,50,97.5,99.5],0).round(0);print('x,y percentiles .5 2.5 50 97.5 99.5\n',a);print('speed',np.percentile(sp[on],[.5,50,99.5]).round(2))
k=np.polyfit(Q[:,0],Q[:,1],2);res=Q[:,1]-np.polyval(k,Q[:,0]);print('band y =',k,'residual .5, 99.5',np.percentile(res,[.5,99.5]).round(1));print('distance (au) at first epoch on CCD',np.percentile(D[on],[.5,50,99.5]).round(1))
dx=np.polyfit(D[on],Q[:,0],1);print('x against distance slope',dx)

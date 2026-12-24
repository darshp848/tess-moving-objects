import sys;sys.argv=['x']
src=open('/home/user/work/pred2.py').read().split("for s,c,d in(")[0];exec(src)
for s,c,d in((3,1,1),(42,3,3),(43,2,4)):
    fd=known.field(s,c,d);w=known.wcs_of(fd);tm=(fd['t0']+fd['t1'])/2+2457000;e=(fd['t1']-fd['t0'])/2-1
    rng=np.random.default_rng(1);PP=[];DD=[]
    for i in range(80):
        u=json.loads(json.dumps(t,default=float));L=u['line'];cd=np.cos(np.radians(L['dec']))
        L['ra']+=rng.normal(0,L['sigma_pos'])/3600/cd;L['dec']+=rng.normal(0,L['sigma_pos'])/3600;L['rate_ra']+=rng.normal(0,L['sigma_rate']);L['rate_dec']+=rng.normal(0,L['sigma_rate'])
        a,b=link.predict(u,[tm,tm-e,tm+e],n=250,seed=i)
        if len(a): PP.append(a);DD.append(b)
    P=np.concatenate(PP);D=np.concatenate(DD);q=np.stack([w.all_world2pix(P[:,i],0,quiet=True) for i in range(3)],1)
    ce=w.all_pix2world([[1024,1024]],0)[0];on=(q[:,0]>0).all(1)&(q[:,0]<2048).all(1)&(link.unit(P[:,0,0],P[:,0,1])@link.unit(*ce)>np.cos(np.radians(12)))
    W=np.exp((np.interp(D,d0,z0)**2-z0.max()**2)/2);v=np.hypot(*((q[:,2]-q[:,1])/(2*e)).T)
    def pc(x,p):
        o=np.argsort(x);c=np.cumsum(W[on][o]);return np.interp(np.array(p)*c[-1],c,x[o])
    print(s,c,d,'BTJD',round(tm-2457000,2),'share',round((W*on).sum()/W.sum(),2),'x',pc(q[on,0,0],[.005,.5,.995]).round(),'y',pc(q[on,0,1],[.005,.5,.995]).round(),'speed',pc(v[on],[.005,.5,.995]).round(2),flush=True)

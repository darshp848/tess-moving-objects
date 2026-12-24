from nights import *; from maps import *
def places_ok(k,ra,de,V,name):
    import glob
    z=np.load(glob.glob(D9+f'z_{k}_*.npz')[0]); Z=np.nan_to_num(z['z'].astype(float)); a,d=float(z['ra']),float(z['de']); cd=np.cos(np.radians(d)); e0,n0=(ra-a)*3600*cd,(de-d)*3600; iv=np.linalg.inv(V); pk=np.argwhere((Z==maximum_filter(Z,7))&(Z>=5)); P=[(E[i,j],N[i,j],Z[i,j]) for i,j in pk]; ch=lambda e,n,o=(0,0):np.array([e-e0-o[0],n-n0-o[1]])@iv@np.array([e-e0-o[0],n-n0-o[1]])
    hit=[(round(e-e0,2),round(n-n0,2),round(s,1),round(ch(e,n),2)) for e,n,s in P if ch(e,n)<5.99]; g=np.random.default_rng(1); c_=0; t=0
    while t<50:
        o=(g.uniform(-200,200),g.uniform(-75,75))
        if np.hypot(*o)<12: continue
        t+=1; c_+=any(ch(e,n,o)<5.99 for e,n,s in P)
    print(name,'hits inside 95%% (E off, N off, S/N, chi2) %s; shifted places passing %d/50'%(hit,c_),flush=True); return [(a+(h[0]+e0)/3600/cd,d+(h[1]+n0)/3600) for h in hit]
def others(ra,de,day,mx=7):
    L=pix.lst(ra,de); o=[]
    for i,v in sorted(L.items(),key=lambda q:'irzg'.find(q[1][2])):
        if i[4:10]==day or len(o)>=mx: continue
        try:
            q=pix.cut(v[0],v[1],ra,de)
            if q is None: continue
            s,x,y,*_=q; G,b=pix.snmap(s); iy,ix=np.indices(s.shape); m=np.hypot(ix-x,iy-y)*.262<.6
            if m.sum()<5 or b[m].any(): continue
            o.append((i[4:10]+v[2],round(float(G[m].max()),1)))
        except Exception: pass
    return o
if __name__=='__main__':
    from fit1 import *
    f=fit(OBS,1); (ra,de,V,w),=pred(f,[58530.1068]); pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(D9+'g1.pkl','wb')); places_ok('c4d_190216_023302',ra,de,V,'16 Feb i')
    for r_,d_,day in ((153.70530,-16.49079,'190216'),(154.52101,-16.49746,'190129'),(154.56198,-16.49434,'190128')): print(day,'same place on other nights',others(r_,d_,day),flush=True)
    O2=OBS+[(58530.1068,153.70530,-16.49079,.15)]; f=fit(O2,1,f['p']); show(f,O2); pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(D9+'g2.pkl','wb'))
    N=[(y,Time(y+'T06:00:00').mjd) for y in ('2018-03-12','2019-06-06','2020-02-01','2020-02-07','2020-02-13','2021-02-24','2025-02-01','2026-12-24')]
    for (n,m),(ra,de,V,w) in zip(N,pred(f,[x[1] for x in N])): print(n,'RA %.5f Dec %.5f 1 sigma %.0f x %.0f'%(ra,de,w[1],w[0]),flush=True)

import sys; sys.path.insert(0,'./second')
import numpy as np, A32 as M
rows=[]
for i in (0,3,4,5,6,7):
    r,c=M.run(M.L.split('\n')[i]); P=c['P']
    m=(c['sx']>12)&(c['sx']<60)|(c['sx']>c['nx']-60); m&=(c['sm']<20.3)
    for q in np.where(m)[0]:
        f=M.fit(c['B'],c['W'],P,c['sx'][q],c['sy'][q],c['R'])
        if not f[5]: continue
        X,Y=c['sky_'](f[0],f[1]); g=c['gi'][q]
        rows.append((i,f[0],c['nx']-1-f[0],(c['gx'][g]-X),(c['gy'][g]-Y),c['sm'][q],f[2]/c['sf']))
    if i==0:
        B,Q,ny=c['B'],c['Q'],c['ny']; B0=c['D']-0
        print('col medians x=8..30',[(x,round(float(np.median(B[300:900,x])/c['sky']),2)) for x in range(8,30)])
        print('mask col',[(x,int((Q[300:900,x]>0).sum())) for x in range(8,18)])
        x,y=16.587,557.241
        s=slice(551,564),slice(9,28); np.set_printoptions(linewidth=200,precision=1,suppress=True); print(B[s]/c['sky']); print(Q[s][5])
        ix,iy=17,557; mod=r['peaks'][0]; f=M.fit(B,c['W'],P,x,y,c['R']); H=M.H
        print('resid'); print(((B[iy-H:iy+H+1,ix-H:ix+H+1]-f[2]*P.at(x-ix,y-iy)-f[3])/c['sky'])[6:19,4:23])
        # local empirical test: blank spots in the same columns
        rng=np.random.default_rng(1); e=[];fl=[]
        for t in range(900):
            Y_=rng.integers(60,2500); 
            if abs(Y_-557)<30: continue
            o=rng.uniform(-.5,.5); X_=17
            if c['seg'][Y_-9:Y_+10,12:27].any(): continue
            d=B[Y_-24:Y_+25,0:49].copy(); w=c['W'][Y_-24:Y_+25,0:49]; d[12:37,X_-12:X_+13]+=f[2]*P.at(x-17,o)
            z=M.fit(d,w,P,x,24+o,c['R']); e.append((z[0]-x,z[1]-24-o)); fl.append(z[2]/f[2])
        e=np.array(e); k=np.isfinite(e[:,0]);print('same-column plants',len(e),np.median(e[k],0),1.48*np.median(abs(e[k]-np.median(e[k],0)),0),np.std(np.array(fl)[k]))
a=np.array(rows); np.save(M.TMP+'/edge.npy',a)
for nm,col in (('left',1),('right',2)):
    for lo,hi in ((12,15),(15,18),(18,22),(22,30),(30,45),(45,60)):
        z=(a[:,col]>=lo)&(a[:,col]<hi)&(np.hypot(a[:,3],a[:,4])<.5)
        if z.sum()>1: print(nm,lo,hi,z.sum(),'dE %.4f dN %.4f'%tuple(np.median(a[z,3:5],0)),'sd %.4f %.4f'%tuple(np.std(a[z,3:5],0)))
z=(a[:,1]<22); print(a[z])

"""TEST F, orbit: both TESS tracks plus the two places of September 2017. Writes the prediction for the images named in the rule."""
from fit2 import *; import dec
q={x['image']:x for x in json.load(open(D+'out/pred_cloud2.json'))}
A=[(q['c4d_170912_015544']['mjd'],'decam',312.29473,-41.84347,2.),(q['c4d_170923_005413']['mjd'],'decam',311.89885,-41.74331,2.)]
F=Joint(add=A); p,c,cov=solve(F); P=draws(F,p,cov); X=F.state(P); print('chi2 %.2f'%c,{k:(round(float(v[0]),3),round(float(v.std()),3)) for k,v in elements(X).items()}); r=F.res(p,raw=True)[0]; m=len(F.sg); print('residuals RA',r[:m].round(1),'\n          Dec',r[m:].round(1)); np.savez(D+'out/cloudF.npz',P=P,X=X,T0=T0)
out=[]
for im in 'c4d_170912_014009 c4d_170923_000316 c4d_170924_235635 c4d_171011_003101 c4d_171017_020508 c4d_171017_020708 c4d_170925_234504 c4d_170908_001556 c4d_190628_070202'.split():
    r0,d0,sd,pa,cv=region(X,q[im]['mjd'],'decam'); e=((r0-q[im]['ra']+180)%360-180)*np.cos(np.radians(d0))*3600; n=(d0-q[im]['dec'])*3600; ch=[c_ for c_,e_ in dec.exps(r0,d0) if e_==im]
    out.append(dict(image=im,band=q[im]['band'],mjd=q[im]['mjd'],ra=float(r0),dec=float(d0),sd=sd.tolist(),chips=ch)); print(im,q[im]['band'],'RA %.5f Dec %.5f sd %.1f x %.1f'%(r0,d0,*sd),'offset from the old place E %.1f N %.1f'%(e,n),'chips',ch)
json.dump(out,open(D+'out/predF.json','w'),indent=0)

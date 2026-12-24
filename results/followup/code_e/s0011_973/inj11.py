"""Injections: 150 orbits of the cloud put as point sources into the CCDs, same detection and cuts. Share recovered per image and on >= 2 nights."""
from c11 import *; import pickle,pix,det,pred11; from scipy.spatial import cKDTree
D='/root/work/fu11/'; pix.D=D+'img/'; N=150; V=json.load(open(D+'cov.json')); S=pred11.clouds('X')[0][1]; idx=np.random.default_rng(9).choice(4000,N,replace=False)
PL=c.places(S,[m[1]+2400000.5+69.184/86400 for m in pred11.IM['X']],pred11.site); real=pix.ccd; Q=pickle.load(open(D+'det_all.pkl','rb')); COL=dict(g=.5,i=-.35,z=-.45); R={}
for Vm in (21.3,22.3):
    got={i[0]:np.zeros(N,bool) for i in pred11.IM['X']}
    for (im,mj,b),(ra,de) in zip(pred11.IM['X'],PL):
        for k,d0 in Q.items():
            if k[0]!='X' or k[1]!=im: continue
            zp=np.nanmedian(d0['mag']+2.5*np.log10(d0['sn'])); zp=zp if np.isfinite(zp) and b!='z' else 24.05
            y,cc=('ls-dr10' if b=='i' else 'ls-dr11'),k[2]; a,w,hd=real(y,cc); a=np.array(a,float); sg=d0['sig']; x,yy=w.all_world2pix(ra[idx],de[idx],0); sn=10**(-.4*(Vm+COL[b]-zp)); A=sn*d0['sd']*2   # peak of the smoothed map is half the amplitude for a filter as wide as the star
            for u,v in zip(x,yy):
                if not(10<u<a.shape[1]-10 and 10<v<a.shape[0]-10): continue
                ui,vi=int(u),int(v); gy,gx=np.mgrid[vi-9:vi+11,ui-9:ui+11]; ok=(vi-9>=0)&(vi+11<=a.shape[0])&(ui-9>=0)&(ui+11<=a.shape[1])
                if ok: p=a[vi-9:vi+11,ui-9:ui+11]; p[np.isfinite(p)&(p!=0)]+=(A*np.exp(-((gx-u)**2+(gy-v)**2)/2/sg**2))[np.isfinite(p)&(p!=0)]
            pix.ccd=lambda *q,a=a,w=w,hd=hd:(a,w,hd); d=det.detect(y,cc); pix.ccd=real
            F=np.load(D+f'fix_{cc}.npy'); cd=np.cos(np.radians(d['dec'].mean())); n=cKDTree(np.c_[F[:,0]*cd,F[:,1]]).query(np.c_[d['ra']*cd,d['dec']])[0]*3600; ok=(n>1)&(d['mask']<.15)&(d['sharp']<1.35)&(d['wide']<1.4)&(d['wide']>.75); h=cKDTree(np.c_[d['ra'][ok]*cd,d['dec'][ok]]).query(np.c_[ra[idx]*cd,de[idx]])[0]*3600; got[im]|=h<.6
        print('V',Vm,im,b,'recovered %.2f'%got[im].mean(),flush=True)
    g=list(got.values()); n3=np.c_[g[0],g[1],g[2]|g[3]].sum(1); print('V',Vm,'on >=1, >=2, 3 nights: %.2f %.2f %.2f'%tuple((n3>=q).mean() for q in (1,2,3)),'g and i %.2f'%(g[0]&g[1]).mean(),flush=True)

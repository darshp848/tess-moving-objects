"""Forced S/N at the predicted place in the six VST exposures (rule 8)."""
import vdet; from vdet import *; from pr3 import load,where,ell; import jt2
f=load(sys.argv[1]); P,_=where(f,[m[1] for m in vst.IMV],[vst.site]*6); from nsc import q
src=open('/root/work/fu11/py/vdet.py').read(); allm=[]
for e,((im,mj,b),(ra,de)) in enumerate(zip(vst.IMV,P)):
    V,w_=ell(ra,de,.2); done=False
    for fn in sorted(glob.glob(D+im[6:]+'_*.npy')):
        k=int(fn.split('_')[-1][:-4]); h=fits.Header.fromstring(open(fn[:-4]+'.hdr').read(),sep='\n'); w=WCS(h); ny,nx=h['NAXIS2'],h['NAXIS1']; x,y=w.all_world2pix(ra[0],de[0],0)
        if not (-150<x<nx+150 and -150<y<ny+150): continue
        a=np.load(fn).astype('f4'); a-=np.median(a[:,5:40]); good=np.zeros_like(a,bool); good[110:ny-110,55:nx-55]=True; a[~good]=np.median(a[good]); A,bad=det2.prep(np.where(a<=1,1,a)); bad|=~good; A[bad]=0
        d=find(A,bad,2.); r_,d_=w.all_pix2world(d['x'],d['y'],0); ra0,de0=map(float,w.all_pix2world(nx/2,ny/2,0)); cd=np.cos(np.radians(de0)); F=fixed(round(ra0,2),round(de0,2),f'{im[6:16]}_{k}'); jb={'g':2,'r':3}[b]; O=F[(F[:,jb]>15)&(F[:,jb]<20)]; br=(d['sn']>60)&(d['mask']==0); Pp=np.c_[(r_[br]-ra0)*cd,d_[br]-de0]*3600; Q_=np.c_[(O[:,0]-ra0)*cd,O[:,1]-de0]*3600; t=cKDTree(Q_); o_=np.argsort(-d['flux'][br])[:250]; v=np.array([Q_[j]-Pp[o_][i] for i,L in enumerate(t.query_ball_point(Pp[o_],100)) for j in L]); H=np.histogram2d(v[:,0],v[:,1],bins=200,range=[[-100,100]]*2)[0]; H=H+np.roll(H,1,0)+np.roll(H,1,1)+np.roll(np.roll(H,1,0),1,1); u=np.unravel_index(H.argmax(),H.shape); T=np.array([[1,0],[0,1],[u[0]-100.,u[1]-100.]],float); X1=np.c_[Pp,np.ones(len(Pp))]
        for r in (2.5,1.5,1.,.7,.5): hh,j=t.query(X1@T); ok=hh<r; T=np.linalg.lstsq(X1[ok],Q_[j[ok]],rcond=None)[0]
        # sky -> pixel: undo T, then the header WCS
        s=np.array([[(ra[0]-ra0)*cd*3600,(de[0]-de0)*3600]])-T[2]; p=s@np.linalg.inv(T[:2]); x,y=map(float,w.all_world2pix(ra0+p[0,0]/3600/cd,de0+p[0,1]/3600,0)); print(im,k,'tie rms %.2f from %d stars, place x %.1f y %.1f'%(hh[ok].std(),ok.sum(),x,y),end=' ')
        if not(70<x<nx-70 and 125<y<ny-125): print('off the CCD'); continue
        m=[]
        for sm in (1.8,1.2/.214): G=gaussian_filter(A,sm); G=G/(1.48*np.median(abs(G[~bad][::5]))); m.append(G)
        xi,yi=int(round(x)),int(round(y)); cut=[g[yi-70:yi+71,xi-70:xi+71] for g in m]; near=F[np.hypot((F[:,0]-ra[0])*cd,F[:,1]-de[0])*3600<4]; print('axes %.1f x %.1f; S/N at place, star filter %.1f (max within 0.8": %.1f), 1.2" filter %.1f (max %.1f); NSC sources within 4":'%(w_[1],w_[0],cut[0][70,70],cut[0][66:75,66:75].max(),cut[1][70,70],cut[1][66:75,66:75].max()),[(round(float((n[0]-ra[0])*cd*3600),1),round(float((n[1]-de[0])*3600),1),round(float(min(n[2:6])),1),n[6]>.5) for n in near],flush=True); allm.append((im,b,cut))
pickle.dump(allm,open(D+'v8.pkl','wb')); S_=[sum(c_[2][q] for c_ in allm)/np.sqrt(len(allm)) for q in (0,1)]
for q,nm in ((0,'star filter'),(1,'1.2 arcsec')):
    s=S_[q]; g=np.random.default_rng(1); med=np.median([c_[2][q] for c_ in allm],0)*np.sqrt(len(allm))/1.2; ct=[]
    for _ in range(2000):
        i,j=g.integers(6,135,2)
        if np.hypot(i-70,j-70)>12: ct.append(s[i-4:i+5,j-4:j+5].max())
    v=s[66:75,66:75].max(); print(nm,'sum of',len(allm),'exposures: S/N at place %.1f, max within 0.8 arcsec %.1f; controls median %.1f 95%% %.1f 99%% %.1f p %.4f; median stack at place %.1f'%(s[70,70],v,np.median(ct),*np.percentile(ct,[95,99]),(1+np.sum(np.array(ct)>=v))/(1+len(ct)),med[66:75,66:75].max()))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,len(allm)+1,figsize=(3*(len(allm)+1),3.3)); [(x.imshow(c_[2][0],vmin=-3,vmax=7,cmap='gray',origin='lower'),x.plot(70,70,'ro',mfc='none',ms=16),x.set_title(c_[0][6:22]+' '+c_[1],fontsize=8)) for x,c_ in zip(ax,allm)]; ax[-1].imshow(S_[0],vmin=-3,vmax=7,cmap='gray',origin='lower'); ax[-1].plot(70,70,'ro',mfc='none',ms=16); ax[-1].set_title('sum'); fig.tight_layout(); fig.savefig('/root/work/fu11/v8.png',dpi=60)

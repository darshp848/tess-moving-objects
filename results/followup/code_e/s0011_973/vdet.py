"""VST exposures: background, WCS tied to NSC DR2, detection (real and with injected sources of V 21.3), catalogue veto."""
from c11 import *; import vs11 as vst,pred11,pickle,det2,glob; from nsc import q; from astropy.wcs import WCS; from astropy.io import fits; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter,maximum_filter,uniform_filter,median_filter; import warnings; warnings.filterwarnings('ignore')
D='/root/work/fu11/v/'; N=200; S=pred11.clouds('X')[0][1]; idx=np.random.default_rng(9).choice(4000,N,replace=False); PLv=c.places(S,[m[1]+2400000.5+69.184/86400 for m in vst.IMV],vst.site); OFF={'g':.5,'r':-.2}
def fixed(ra,de,tag):
    f=D+f'fix_{tag}.npy'
    if not os.path.exists(f):
        m=q(f"SELECT ra,dec,gmag,rmag,imag,zmag,deltamjd FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},0.16)",tries=6); np.save(f,np.array([[float(x[a] or 99) for a in ('ra','dec','gmag','rmag','imag','zmag','deltamjd')] for x in m]))
    return np.load(f)
def find(a,bad,sg,smin=4.):
    G=gaussian_filter(a,sg); n=64; ny,nx=G.shape; B=np.array([[1.48*np.median(abs(G[i:i+n:3,j:j+n:3]-np.median(G[i:i+n:3,j:j+n:3]))) for j in range(0,nx-n//2,n)] for i in range(0,ny-n//2,n)]); B=median_filter(B,3); B=np.where(B<=0,np.median(B[B>0]),B); sd=np.kron(B,np.ones((n,n))); sd=np.pad(sd,((0,max(0,ny-sd.shape[0])),(0,max(0,nx-sd.shape[1]))),mode='edge')[:ny,:nx]; H=gaussian_filter(a,sg/2)/sd; H2=gaussian_filter(a,sg*1.6)/sd; G=G/sd; r,k=np.where((G==maximum_filter(G,5))&(G>=smin)); return dict(x=k.astype(float),y=r.astype(float),sn=G[r,k],flux=G[r,k]*sd[r,k],sharp=H[r,k]/G[r,k],wide=H2[r,k]/G[r,k],mask=uniform_filter(bad.astype(float),9)[r,k],med=np.median(B))
def main():
    out={}
    for e,(im,mj,b) in enumerate(vst.IMV):
        for f in sorted(glob.glob(D+im[6:]+'_*.npy')):
            k=int(f.split('_')[-1][:-4]); h=fits.Header.fromstring(open(f[:-4]+'.hdr').read(),sep='\n'); w=WCS(h); a=np.load(f).astype('f4'); ny,nx=a.shape; dark=np.median(a[:,5:40]); a-=dark; good=np.zeros_like(a,bool); good[110:ny-110,55:nx-55]=True; sat=a>55000; m=np.median(a[good]); a[~good]=m; A,bad=det2.prep(np.where(a<=1,1,a)); bad|=~good; A[bad]=0
            d=find(A,bad,2.); ra,de=w.all_pix2world(d['x'],d['y'],0); ra0,de0=map(float,w.all_pix2world(nx/2,ny/2,0)); cd=np.cos(np.radians(de0)); F=fixed(round(ra0,2),round(de0,2),f'{im[6:16]}_{k}'); jb={'g':2,'r':3}[b]; O=F[(F[:,jb]>15)&(F[:,jb]<20)]; br=(d['sn']>60)&(d['mask']==0); P=np.c_[(ra[br]-ra0)*cd,de[br]-de0]*3600; Q_=np.c_[(O[:,0]-ra0)*cd,O[:,1]-de0]*3600; t=cKDTree(Q_)
            o_=np.argsort(-d['flux'][br])[:250]; pr=t.query_ball_point(P[o_],100); v=np.array([Q_[j]-P[o_][i] for i,L in enumerate(pr) for j in L]); H=np.histogram2d(v[:,0],v[:,1],bins=200,range=[[-100,100]]*2)[0]; H=H+np.roll(H,1,0)+np.roll(H,1,1)+np.roll(np.roll(H,1,0),1,1); u=np.unravel_index(H.argmax(),H.shape); o=np.array([u[0]-100.,u[1]-100.]); T=np.array([[1,0],[0,1],[0,0]],float); T[2]=o; print('  shift',o,'votes %d, median of others %d'%(H.max(),np.percentile(H,99.9)),flush=True)
            for r in (2.5,1.5,1.,.7,.5):
                Z=np.c_[P,np.ones(len(P))]@T; hh,j=t.query(Z); ok=hh<r; T=np.linalg.lstsq(np.c_[P,np.ones(len(P))][ok],Q_[j[ok]],rcond=None)[0]
            def sky(x,y): r_,d_=w.all_pix2world(x,y,0); z=np.c_[(r_-ra0)*cd*3600,(d_-de0)*3600,np.ones(len(x))]@T; return ra0+z[:,0]/3600/cd,de0+z[:,1]/3600
            rms=hh[ok].std(); fl=d['flux'][br][ok]; Zp=np.median(O[j[ok],jb]+2.5*np.log10(fl))
            # star width from the image: compare smoothing widths
            sg=2.; bestw=None
            yy,xx=np.indices((21,21))-10; st=[]
            for x,y,s_ in zip(d['x'][br],d['y'][br],d['sn'][br]):
                if s_<300 and 60<x<nx-60 and 120<y<ny-120:
                    q_=A[int(y)-10:int(y)+11,int(x)-10:int(x)+11]; y1,x1=np.where(q_>q_.max()/2); st.append(np.sqrt(len(x1)/np.pi)*2/2.355)
            sg=float(np.clip(np.median(st),1.2,4.)) if st else 2.
            def full(A):
                d=find(A,bad,sg); R,Dc=sky(d['x'],d['y']); fx=F[F[:,6]>.5]; h1=cKDTree(np.c_[fx[:,0]*cd,fx[:,1]]).query(np.c_[R*cd,Dc])[0]*3600; s=(d['sn']>30)&(d['sn']<300)&(h1<.6); Z=np.median(d['flux'][s]); d.update(ra=R,dec=Dc,near=h1); d['sharp']/=np.median(d['sharp'][s]); d['wide']/=np.median(d['wide'][s]); return d
            d=full(A); s=(d['sn']>30)&(d['sn']<600)&(d['near']<.5); hh2,jj=cKDTree(np.c_[O[:,0]*cd,O[:,1]]).query(np.c_[d['ra'][s]*cd,d['dec'][s]]); g_=hh2*3600<.5; Zp=np.median(O[jj[g_],jb]+2.5*np.log10(d['flux'][s][g_])); d['mag']=Zp-2.5*np.log10(d['flux'])
            # injection
            gx=np.arange(0,nx,40); gy=np.arange(0,ny,40); XX,YY=map(np.ravel,np.meshgrid(gx,gy)); rr,dd=sky(XX,YY); from scipy.interpolate import griddata
            ra_,de_=PLv[e][0][idx],PLv[e][1][idx]; X_=griddata(np.c_[rr*cd,dd],XX,np.c_[ra_*cd,de_]); Y_=griddata(np.c_[rr*cd,dd],YY,np.c_[ra_*cd,de_]); Ai=A.copy(); amp=2*10**(-.4*(21.3+OFF[b]-Zp))
            for x,y in zip(X_,Y_):
                if np.isfinite(x) and 65<x<nx-65 and 120<y<ny-120: xi,yi=int(x),int(y); g1,g2=np.mgrid[yi-12:yi+13,xi-12:xi+13]; Ai[yi-12:yi+13,xi-12:xi+13]+=(amp*np.exp(-((g2-x)**2+(g1-y)**2)/2/sg**2)).astype('f4')
            di=full(Ai); out[(e,k)]=dict(real=d,inj=di,sg=sg,zp=Zp)
            print(im,k,b,'match rms %.2f arcsec'%rms,ok.sum(),'width %.2f px'%sg,'5 sigma depth %.2f'%(Zp-2.5*np.log10(5*d['med'])),'sources',len(d['ra']),'uncatalogued S/N>5',((d['near']>1)&(d['sn']>5)&(d['mask']<.1)).sum(),flush=True); pickle.dump(out,open(D+'vdet.pkl','wb'))
if __name__=='__main__': main()

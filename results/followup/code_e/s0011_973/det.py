"""Own detection on DECam pixels (Legacy viewer CCDs): matched filter, S/N >= 5, minus sources that NSC DR2 saw on other nights."""
from c11 import *; import pix,pred11,pickle; from nsc import q
from scipy.ndimage import gaussian_filter,maximum_filter,median_filter,uniform_filter,label
from scipy.spatial import cKDTree
D='/root/work/fu11/'; pix.D=D+'img/'
def fixed(ra,de,R,tag):
    f=D+f'fix_{tag}.npy'
    if not os.path.exists(f):
        m=q(f"SELECT ra,dec,gmag,rmag,imag,zmag FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},{R}) AND deltamjd>0.5",tries=5); np.save(f,np.array([[float(x[a] or 99) for a in ('ra','dec','gmag','rmag','imag','zmag')] for x in m]))
    return np.load(f)
def detect(y,ccd,smin=5.):
    a,w,hd=pix.ccd(y,ccd); a=np.array(a,float); bad=~np.isfinite(a)|(a==0); a[bad]=np.nan
    sg=pix.seeing(np.nan_to_num(a)); med=np.nanmedian(a); a=np.where(bad,0,a-med); W=(~bad).astype(float)
    # local background: block medians
    n=128; ny,nx=a.shape; B=np.array([[np.median(b[g]) if (g:=(~bad[i:i+n,j:j+n])).sum()>2000 else 0 for j in range(0,nx,n) for b in [a[i:i+n,j:j+n]]] for i in range(0,ny,n)])
    from scipy.ndimage import zoom
    a-=np.where(bad,0,np.kron(gaussian_filter(B,.7),np.ones((n,n)))[:ny,:nx]); G=gaussian_filter(a,sg)
    s=1.48*np.median(abs(G[~bad][::7])); G/=s; pk=(G==maximum_filter(G,5))&(G>=smin); r,c_=np.where(pk); R,De=w.all_pix2world(c_,r,0)
    # sharpness: flux in narrow against wide filter (cosmic rays are sharper than stars)
    H=gaussian_filter(a,sg/2)/s; H2=gaussian_filter(a,sg*1.6)/s; sh=H[r,c_]/G[r,c_]; wd=H2[r,c_]/G[r,c_]; st=(G[r,c_]>30)&(G[r,c_]<300)
    # neighbourhood masked share
    M=uniform_filter(bad.astype(float),9)[r,c_]
    e=hd.get('EXPTIME'); zp=None
    return dict(ra=R,dec=De,sn=G[r,c_],sharp=sh/np.median(sh[st]),wide=wd/np.median(wd[st]),mask=M,sig=sg,x=c_,y=r,sd=s,goodarea=(~bad).mean())
def zeropoint(d,F,b):
    j={'g':2,'r':3,'i':4,'z':5}[b]; f=F[F[:,j]<21.5]; cd=np.cos(np.radians(d['dec'].mean())); t=cKDTree(np.c_[f[:,0]*cd,f[:,1]]); s=(d['sn']>30)&(d['sn']<1000); h,i=t.query(np.c_[d['ra'][s]*cd,d['dec'][s]]); o=h<.6/3600; z=f[i[o],j]+2.5*np.log10(d['sn'][s][o]); return np.median(z),1.48*np.median(abs(z-np.median(z))),o.sum()
if __name__=='__main__':
    V=json.load(open(D+'cov.json')); out={}
    for key,L in V.items():
        k,lab,im=key.split()
        if lab not in sys.argv[1:] or (lab=='fwd' and '1907' not in im): continue
        b={i[0]:i[2] for i in pred11.IM[k]}[im]
        for v in sorted({tuple(x[2]) for x in L if x[2]}):
            try: d=detect(v[0],v[1])
            except Exception as e: print(key,v,'failed',str(e)[:100],flush=True); continue
            ra0,de0=np.median(d['ra']),np.median(d['dec']); F=fixed(ra0,de0,.21,v[1]); cd=np.cos(np.radians(de0)); t=cKDTree(np.c_[F[:,0]*cd,F[:,1]]); h,i=t.query(np.c_[d['ra']*cd,d['dec']]); d['near']=h*3600; d['nearmag']=F[i,2:].min(1); zp,zs,n=zeropoint(d,F,b); d['mag']=zp-2.5*np.log10(d['sn'])
            print(key,v[1],'star sigma %.2f px, sources %d, zero point from %d stars +-%.2f, 5 sigma depth %.2f, not in catalogue (1 arcsec) %d'%(d['sig'],len(h),n,zs,zp-2.5*np.log10(5),(d['near']>1).sum()),flush=True); d['band']=b; out[(k,im,v[1])]=d
            pickle.dump(out,open(D+'det_'+'_'.join(sys.argv[1:])+'.pkl','wb'))

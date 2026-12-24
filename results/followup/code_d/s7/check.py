"""Predicted places on the Legacy viewer CCDs: S/N inside the region, same place on other nights, shifted places. check.py FITFILE ref:mjd_mid ..."""
import sys,pickle,re,numpy as np
sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b','/home/user/tess-moving-objects/results/followup/code_d/s7']
from fit import *; from scipy.ndimage import maximum_filter,gaussian_filter,binary_dilation; import warnings; warnings.filterwarnings('ignore')
def cloud(s,lo,hi): C=f.Cloud.__new__(f.Cloud); Q=orbit.pack(fr,s,np.zeros(len(s))); C.O=orbit.Orbits(Q['bary'],Q['jd'],T7+lo-20,T7+hi+20,h=8.); C.T0=T7; return C
def smap(name,ra,de,half,lay='ls-dr10'):
    a,w=f.ccd_image(name,lay,D+'ccd'); x,y=[int(round(float(v))) for v in w.all_world2pix(ra,de,0)]
    if not(-half<x<a.shape[1]+half and -half<y<a.shape[0]+half): return None
    y0,x0=max(0,y-half),max(0,x-half); s=np.array(a[y0:y+half+1,x0:x+half+1],float)
    if min(s.shape)<40: return None
    bad=~np.isfinite(s)|(s==0); med=np.median(s[~bad]); s=np.where(bad,0,s-med); G=gaussian_filter(s,1.7); sd=1.48*np.median(abs(G[~bad]-np.median(G[~bad]))); yy,xx=np.indices(s.shape); r,d=w.all_pix2world(xx+x0,yy+y0,0); return G/sd,r,d,s,bad
def ok_(bad,_=None):
    """Pixels with no bad pixel and no CCD edge within 3 arcsec (the border of the cutout counts as an edge)."""
    b=np.pad(bad,1,constant_values=True); return ~binary_dilation(b,iterations=11)[1:-1,1:-1]
def a_shape(n): return None
def one(C,ref,mjd,nother=12,log=True):
    U=C.at(mjd,'decam'); m=U.mean(1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; E,N=f.offsets(U,ra,de); cv=np.cov(E,N)+np.eye(2)*.12**2; iv=np.linalg.inv(cv); L=np.sqrt(np.linalg.eigvalsh(cv)[::-1]); near=f.legacy_at(ra,de); me=[q for q in near if q[1]==ref]
    print('==',ref,'pred %.6f %.6f 1 sigma %.2f x %.2f"'%(ra,de,*L),'exposures here',len(near),flush=True)
    if not me: print('   place not on a CCD of it'); return None
    half=int(max(150,3.5*L[0]/.262+60)); q=smap(me[0][0],ra,de,half)
    if q is None: print('   edge'); return None
    sn,R,Q,im,bad=q; c=np.cos(np.radians(de)); X,Y=(R-ra)*c*3600,(Q-de)*3600; ch=lambda x,y: iv[0,0]*x*x+2*iv[0,1]*x*y+iv[1,1]*y*y; lim=max(5.99,(.5/L[1])**2); ot=[]
    for n_,rf in [z for z in near if abs(int(z[1][4:10])-int(ref[4:10]))>0][:nother]:
        try: m=smap(n_,ra,de,half+14)
        except Exception as e: continue
        if m is not None: ot.append((rf,*m[:3],ok_(m[4],a_shape(n_))))
    pk=[]
    for a,b in zip(*np.where((sn==maximum_filter(sn,7))&(sn>=4.))):
        v=[]
        for o_ in ot:
            g=np.hypot((o_[2]-R[a,b])*c,o_[3]-Q[a,b])*3600<.6
            if g.any() and o_[4][g].all(): v.append(o_[1][g].max())
        pk.append((X[a,b],Y[a,b],sn[a,b],max(v) if v else np.nan,len(v),R[a,b],Q[a,b],a,b))
    tr=[p for p in pk if p[2]>=5 and p[4]>=3 and p[3]<3.5]; rng=np.random.default_rng(1); cnt=0
    for _ in range(50):
        dx,dy=rng.uniform(-.6,.6,2)*min(half*.262,60); cnt+=any(ch(p[0]-dx,p[1]-dy)<lim for p in tr)
    print('   other nights',len(ot),'lone sources in the cutout',len(tr),'shifted places that pass %d/50'%cnt,'bad pixels within 2"',int(bad[np.hypot(X,Y)<2].sum()))
    for p in sorted(pk,key=lambda p:ch(p[0],p[1])):
        if ch(p[0],p[1])<max(lim,9)*2: print('     source E %.2f N %.2f chi2 %.1f S/N %.1f other nights max %.1f of %d  %.6f %.6f'%(p[0],p[1],ch(p[0],p[1]),*p[2:7]),'PASS' if p in tr and ch(p[0],p[1])<lim else '')
    r=np.hypot(X,Y); print('   highest S/N within 1" of the middle %.1f'%sn[r<1].max()); st=[(p[2]) for p in pk]; return dict(ra=ra,de=de,pk=pk,sn=sn,X=X,Y=Y,im=im,tr=tr,chi=ch,lim=lim)
if __name__=='__main__':
    o,s=pickle.load(open(D+sys.argv[1],'rb')); J=[a.split(':') for a in sys.argv[2:]]; d=[float(b)-m0 for _,b in J]; C=cloud(s[:1500],min(d+[-5]),max(d+[5]))
    for a,b in J: one(C,a,float(b))

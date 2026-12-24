from env import *
from search import followup as f
import warnings; warnings.filterwarnings('ignore')
from scipy.spatial import cKDTree
s=open(SC/'vst2.py').read(); s=s[s.index('FN='):s.index('BR=dict')]; from astropy.io import fits; exec(s)
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,4000,-100,20); n=C.O.X.shape[2]; hid={}
for ref,b in (('190227_092325','i'),('190215_074213','g')):
    J=json.load(open(SC/f'dg_{ref}.json')); ra,de=known.unit2sky(C.at(J['mjd'],'decam')); ok=np.zeros(n,bool); val=np.zeros(n)
    for ch in J['chips']:
        a,w=f.ccd_image(ch,'ls-dr10',SC/'ccd'); a=np.array(a,float); x,y=w.all_world2pix(ra,de,0); H,W=a.shape; k=np.where((x>9)&(x<W-10)&(y>9)&(y<H-10))[0]; G=gaussian_filter(np.where(np.isfinite(a),a,0)-np.nanmedian(a),1.7) if 'gaussian_filter' in globals() else None
        if G is None:
            from scipy.ndimage import gaussian_filter; G=gaussian_filter(np.where(np.isfinite(a),a,0)-np.nanmedian(a),1.7)
        sd=1.48*np.median(np.abs(G)); 
        for i in k:
            X,Y=int(round(x[i])),int(round(y[i])); q=a[Y-3:Y+4,X-3:X+4]; ok[i]|=np.isfinite(q).all() and (q!=0).all(); val[i]=max(val[i],(G[Y-5:Y+6,X-5:X+6]/sd).max())
    lim={'i':.33*81,'g':.33*41}[b]; hid[b+'Feb']=~ok|(val>lim); print(b,'off good pixels',(~ok).mean().round(3),'blend with a source above a third of the expected brightness',(ok&(val>lim)).mean().round(3))
for b in 'rg':
    m=FN[b][1]; ra,de=known.unit2sky(C.at(m)); t=T[b]; c=np.cos(np.radians(-30.6)); X=np.c_[(t[:,0]-215.5)*c*3600,(t[:,1]+30.6)*3600]; Y=np.c_[(ra-215.5)*c*3600,(de+30.6)*3600]; near=cKDTree(X).query(Y)[0]; br=t[:,2]<(22.4 if b=='r' else 23.3); d=cKDTree(X[br]).query(Y)[0]; vb=t[:,2]<17.5; dv=cKDTree(X[vb]).query(Y)[0]
    # chip gap: no list source within 25 arcsec
    gap=near>22; blend=(d<1.5)|(dv<7); hid[b+'Mar']=gap|blend; print(b,'gap',gap.mean().round(3),'blend',(blend&~gap).mean().round(3))
A=np.array(list(hid.values())); print(list(hid)); print('orbits hidden on 0,1,2,3,4 nights',np.bincount(A.sum(0),minlength=5)/n)
k=A.all(0)
if k.any(): e=C.q['el']; print('hidden everywhere: r',np.percentile(e['r'][k],[5,50,95]).round(2),'e',np.percentile(e['e'][k],[5,50,95]).round(2))
k3=A.sum(0)>=3; print('3 or more',k3.mean())
np.savez(SC/'hid.npz',A=A)

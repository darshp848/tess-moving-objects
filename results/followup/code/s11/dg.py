from env import *
from search import followup as f
import re,warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import maximum_filter, gaussian_filter
from scipy.spatial import cKDTree
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,1500,-100,115); cache=SC/'ccd'
X=[('190227_092325','i',58541.3918),('190215_074213','g',58529.3215),('190715_015718','z',58679.082),('190715_015919','z',58679.0833),('190814_002000','z',58709.0148)]
out={}
for ref,filt,mjd in X:
    U=C.at(mjd,'decam'); ra0,de0,L,W=C.middle(mjd,'decam'); E,N=f.offsets(U,ra0,de0); c=np.cos(np.radians(de0)); T=cKDTree(np.c_[E,N])
    # chips: ask at points spread over the region
    P=np.c_[E,N]; pts=[P[0]]
    for _ in range(9): d=np.min([np.hypot(*(P-q).T) for q in pts],0); pts.append(P[d.argmax()])
    def at(q):
        try: return f.legacy_at(ra0+q[0]/3600/c,de0+q[1]/3600)
        except Exception as e: return []
    with ThreadPoolExecutor(4) as p: LL=list(p.map(at,pts))
    chips=sorted({x[0] for L_ in LL for x in L_ if ref in x[1]}); cover=np.mean([any(ref in x[1] for x in L_) for L_ in LL]); near=sorted({x for L_ in LL for x in L_ if ref[:6] not in x[1]}); print('==',ref,filt,'chips',chips,'points covered',cover,'other images',len(near),flush=True)
    det=[]; 
    for ch in chips:
        try: a,w=f.ccd_image(ch,'ls-dr10',cache)
        except Exception as e: print('  no pixels',ch,str(e)[:80]); continue
        a=np.array(a,float); bad=~np.isfinite(a)|(a==0); a=np.where(bad,0,a-np.median(a[~bad])); G=gaussian_filter(a,1.7); sd=1.48*np.median(np.abs(G[~bad]-np.median(G[~bad]))); sn=G/sd; yy,xx=np.where((sn==maximum_filter(sn,7))&(sn>=5)); r,d=w.all_pix2world(xx,yy,0); e,n=(r-ra0)*c*3600,(d-de0)*3600
        q=T.query(np.c_[e,n])[0]; k=q<25; print('  ',ch,a.shape,'sources',len(xx),'near region',k.sum(),flush=True)
        for i in np.where(k)[0]: det.append(dict(chip=ch,x=int(xx[i]),y=int(yy[i]),ra=float(r[i]),dec=float(d[i]),E=float(e[i]),N=float(n[i]),sn=float(sn[yy[i],xx[i]]),near_orbit=float(q[i])))
    json.dump(dict(ref=ref,filt=filt,mjd=mjd,ra0=ra0,de0=de0,L=L,W=W,det=det,near=near,chips=chips),open(SC/f'dg_{ref}.json','w'))
    print('  detections',len(det),flush=True)

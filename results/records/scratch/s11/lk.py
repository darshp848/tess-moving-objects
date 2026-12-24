from env import *
from search import followup as f
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,maximum_filter
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,20000,-90,-30,h=4.)
P={}
for ref,b in (('190227_092325','i'),('190215_074213','g')):
    J=json.load(open(SC/f'dg_{ref}.json')); U=C.at(J['mjd'],'decam'); E,N=f.offsets(U,J['ra0'],J['de0']); P[b]=np.c_[E,N]
    a,w=f.ccd_image(J['chips'][0],'ls-dr10',SC/'ccd'); a=np.array(a,float); bad=~np.isfinite(a)|(a==0); a=np.where(bad,0,a-np.median(a[~bad])); G=gaussian_filter(a,1.7); sd=1.48*np.median(np.abs(G[~bad])); d=[x for x in J['det'] if x.get('cat_sep',9)<.4 and 5<x['cat_flux']<60 and x['chip']==J['chips'][0]]
    ap=[]; 
    for x in d:
        s=a[max(0,x['y']-12):x['y']+13,max(0,x['x']-12):x['x']+13]; yy,xx=np.indices(s.shape); ap.append(s[np.hypot(yy-12,xx-12)<9].sum()/x['cat_flux'] if s.shape==(25,25) else np.nan)
    print(b,'counts per nMgy in a 2.4 arcsec aperture',round(np.nanmedian(ap),1),'n',len(ap),'so mag 20.2 =',round(np.nanmedian(ap)*10**(.4*(22.5-20.2))),'mag 21.2 =',round(np.nanmedian(ap)*10**(.4*(22.5-21.2))))
T=cKDTree(np.c_[P['i'],P['g']])
for sig in (1.5,3.):
    L={}
    for b in 'ig':
        q=np.load(SC/f'ext_{b}_{sig}.npz'); z=q['z']; pk=(z==maximum_filter(z,int(3*sig/.5)))&(z>4.5); j,i=np.where(pk); xy=np.c_[q['gx'][i],q['gy'][j]]; L[b]=(xy,z[j,i])
    for tol in (5.,):
        X=np.array([[*a,*c] for a in L['i'][0] for c in L['g'][0]]); Z=np.array([[a,c] for a in L['i'][1] for c in L['g'][1]]); near=T.query(X,distance_upper_bound=tol*np.sqrt(2))[0]; k=np.isfinite(near); cnt=[]
        rng=np.random.default_rng(0)
        for _ in range(50): o=rng.uniform(-45,45,4); cnt.append(int(np.isfinite(T.query(X+o,distance_upper_bound=tol*np.sqrt(2))[0]).sum()))
        print('sigma',sig,'pairs linked',k.sum(),'shifted copies median',np.median(cnt),'range',min(cnt),max(cnt))

"""Rule 3. rule3.py: controls and injected orbits only.  rule3.py target: the target too."""
import sys,glob,pickle,json,itertools,numpy as np,csv
sys.path[:0]=['/home/user/fu','/home/user/tess-moving-objects/results/followup/code_d/s7']
from search import followup as f,orbit; from scipy.spatial import cKDTree; from matplotlib.path import Path as Poly
from refine import EXP
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; T='target' in sys.argv; SET=sys.argv[-1] if sys.argv[-1].startswith('refined') else 'refined_1'
def load(p,num,txt):
    R=[]; 
    for fn in sorted(glob.glob(D+'dec/'+p)): R+=list(csv.DictReader(open(fn)))
    g=lambda v: float(v) if v not in ('','null',None) else np.nan
    return {**{k:np.array([g(r[k]) for r in R]) for k in num},**{k:np.array([r[k] for r in R]) for k in txt}}
M=load('meas_*.csv',['ra','dec','mjd','mag_auto','magerr_auto','fwhm','class_star','flags'],['exposure','filter','ccdnum']); L=load('ls_*.csv',['ra','dec','snr_g','snr_r','snr_z','mag_g','mag_r','mag_z'],['type']); c0=np.cos(np.radians(3.)); xy=lambda r,d:np.c_[(np.asarray(r)-122.)*c0*3600,(np.asarray(d)-3.)*3600]
A=xy(M['ra'],M['dec']); TA=cKDTree(A); TL=cKDTree(xy(L['ra'],L['dec'])); X=[EXP[1],EXP[2],EXP[3],EXP[4]]; BAND={'g':'grz','z':'grz','r':'grz'}; lone=[]; MAG=dict(r=(21.6,23.3),g=(22.2,24.3),z=(21.1,22.7)); print('measurements',len(A),'exposures',len(set(M['exposure'])),'Legacy',len(L['ra']))
for x in X:
    k=np.where(np.char.startswith(M['exposure'],x[0]))[0]; k=k[1.0857/M['magerr_auto'][k]>=5]; st=np.zeros(len(k),bool)
    for j,nb in enumerate(TA.query_ball_point(A[k],1.)): st[j]=(np.abs(M['mjd'][nb]-M['mjd'][k[j]])>.3).any()
    oth=[b for b in 'grz' if b!=x[1]]; sl=np.nanmax([np.nan_to_num(L['snr_'+b]) for b in oth],0)
    for j,nb in enumerate(TL.query_ball_point(A[k],1.)): st[j]|=(sl[nb]>=4).any() if nb else False
    m=M['mag_auto'][k]; g=~st&(m>MAG[x[1]][0])&(m<MAG[x[1]][1]); n=k[g]; _,u=np.unique(np.round(A[n]),axis=0,return_index=True); n=n[u]; lone.append(n); print(x[0],x[1],'sources',len(k),'lone, any magnitude',(~st).sum(),'lone in range',len(n),'per square arcmin',round(len(n)/(60*54),3))
S=pickle.load(open(D+SET+'.pkl','rb')); m0=2457000+S['t0']-2400000.5; C=f.Cloud(S,30000,-110,20,h=2.); P=np.stack([xy(*f.known.unit2sky(C.at(x[2]+x[3]/2/86400,'decam'))) for x in X],1); print('orbits',P.shape)          # (orbits, images, 2)
# coverage by the CCDs
ch=list(csv.DictReader(open(D+'dec/chips.csv'))); cov=np.zeros(P.shape[:2],bool)
for i,x in enumerate(X):
    for c in ch:
        if c['exposure'].startswith(x[0]): v=xy([float(c[f'vertex_ra{q}']) for q in (1,2,3,4)],[float(c[f'vertex_dec{q}']) for q in (1,2,3,4)]); w=v[np.argsort(np.arctan2(*(v-v.mean(0)).T))]; cov[:,i]|=Poly(w).contains_points(P[:,i])
print('share of orbits on a CCD per image',cov.mean(0).round(2),'in 3 or more',(cov.sum(1)>=3).mean().round(2),'with 2 nights'); LT=[cKDTree(A[n]) for n in lone]
def local(combo,pts,off):
    """Best allowed orbit through the points: linear model of the cloud around the nearest orbits. Returns the largest miss in arcsec."""
    Y=P[:,combo].reshape(len(P),-1)+np.tile(off,len(combo)); y=pts.ravel(); d=((Y-y)**2).sum(1); k=np.argsort(d)[:250]; Z=Y[k]; m=Z.mean(0); U,s,V=np.linalg.svd((Z-m)/np.sqrt(len(k)),full_matrices=False); a=(V@(y-m)); lam=.15**2; b=s**2/(s**2+lam)*a; r=y-m-V.T@b; return float(np.hypot(*r.reshape(-1,2).T).max()),float((b**2/np.maximum(s**2,1e-6)).sum()),k[0]
def search(off,extra=None,tol=6.):
    near=[]
    for i in range(4):
        d,j=LT[i].query(P[:,i]+off,distance_upper_bound=200); lo,hi=(P[:,i]+off).min(0)-tol,(P[:,i]+off).max(0)+tol; near.append(None)
    # for every orbit list lone sources within tol, then collect distinct combinations of 3 or 4 images
    lst=[LT[i].query_ball_point(P[:,i]+off,tol) for i in range(4)]; H=np.array([[len(q)>0 for q in l] for l in lst]).T; combos=set()
    for o in np.where(H.sum(1)>=3)[0]:
        im=np.where(H[o])[0]
        for r in range(3,len(im)+1):
            for sub in itertools.combinations(im,r): combos.update((tuple(int(q) for q in sub),pk) for pk in itertools.product(*[lst[i][o] for i in sub]))
    out=[]
    for im,pk in combos:
        miss,chi,o=local(list(im),np.array([A[lone[i]][j] for i,j in zip(im,pk)]),off)
        if miss<.6 and chi<25: out.append((im,pk,miss,chi,o))
    return out,len(combos)
rng=np.random.default_rng(4); n=c=t=0; NC=300
while n<NC:
    a=rng.uniform(0,2*np.pi); r=rng.uniform(60,480); q,m=search(np.array([r*np.cos(a),r*np.sin(a)])); n+=1; c+=len(q)>0; t+=m
print('moved regions that pass:',c,'of',n,'; combinations tried per region',t/n,flush=True)
# injected orbits: fresh places with 0.1 arcsec errors, only from orbits not used as the nearest one
ok=n=0
for o in rng.choice(np.where(cov.sum(1)>=3)[0],200): im=list(np.where(cov[o])[0]); y=P[o,im]+rng.normal(0,.1,(len(im),2)); keep=P[o].copy(); P[o]=1e6; ok+=local(im,y,np.zeros(2))[0]<.6; P[o]=keep; n+=1
print('allowed orbits accepted by the orbit test',ok,'of',n)
if T:
    q,m=search(np.zeros(2)); print('TARGET: combinations tried',m,'pass',len(q)); 
    for im,pk,miss,chi,o in sorted(q,key=lambda v:(-len(v[0]),v[3])):
        print(' images',[X[i][0]+X[i][1] for i in im],'miss',round(miss,2),'chi2 in the cloud',round(chi,1)); [print('    %.6f %.6f mag %.2f +- %.2f fwhm %.2f star %.2f flags %d'%tuple(M[k][lone[i][j]] for k in ('ra','dec','mag_auto','magerr_auto','fwhm','class_star','flags'))) for i,j in zip(im,pk)]
    for i in range(4): d,_=cKDTree(P[:,i]).query(A[lone[i]]); print('  ',X[i][0],'lone sources within 3" of an allowed place:',(d<3).sum())

# how many sources are present in both images of one night, slow, and absent from the Legacy Surveys catalogue? whole chip
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,re,time,numpy as np,requests,json; sys.path.insert(0,S); import d18
from scipy.ndimage import gaussian_filter,maximum_filter; from scipy.spatial import cKDTree
def src(c,th=5):
    a,w=d18.ccd(c); a=np.array(a,float); bad=~np.isfinite(a)|(a==0); a[bad]=np.nan; n=128; b=np.zeros_like(a)
    for y in range(0,a.shape[0],n):
        for x in range(0,a.shape[1],n): b[y:y+n,x:x+n]=np.nanmedian(a[y:y+n,x:x+n]) if np.isfinite(a[y:y+n,x:x+n]).any() else 0
    a=np.where(bad,0,a-b); G=gaussian_filter(a,1.7); sd=1.48*np.median(abs(G)); s=G/sd; yy,xx=np.where((s==maximum_filter(s,7))&(s>th)); r,d=w.all_pix2world(xx,yy,0); 
    # cosmic rays: sharp peaks
    sh=a[yy,xx]/G[yy,xx]; return r,d,s[yy,xx],sh,a.shape,w
def one(a,b,ra,de):
    A,B=src(a),src(b); q=lambda r,d:np.c_[(r-ra)*np.cos(np.radians(de)),d-de]*3600; m=[]; r0,r1,d0,d1=A[0].min(),A[0].max(),A[1].min(),A[1].max()
    s=f"SELECT ra,dec FROM ls_dr10.tractor WHERE ra BETWEEN {r0} AND {r1} AND dec BETWEEN {d0} AND {d1}"
    for k in range(4):
        r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s,MAXREC=200000),timeout=(20,120))
        if r.ok and r.text.startswith('ra'): break
        time.sleep(3)
    K=np.array([[float(v) for v in l.split(',')] for l in r.text.split('\n')[1:] if ',' in l]); kt=cKDTree(q(K[:,0],K[:,1])); pa,pb=q(A[0],A[1]),q(B[0],B[1]); ta=kt.query(pa)[0]>1.5; tb=kt.query(pb)[0]>1.5
    x0,x1=max(pa[:,0].min(),pb[:,0].min()),min(pa[:,0].max(),pb[:,0].max()); y0,y1=max(pa[:,1].min(),pb[:,1].min()),min(pa[:,1].max(),pb[:,1].max()); area=(x1-x0)*(y1-y0)/3.6e3**2; ib=lambda p:(p[:,0]>x0)&(p[:,0]<x1)&(p[:,1]>y0)&(p[:,1]<y1)
    ua,ub=ta&ib(pa),tb&ib(pb); D,I=cKDTree(pb[ub]).query(pa[ua],distance_upper_bound=.8); ok=np.isfinite(D); print(a,b,'sources',len(pa),len(pb),'catalogue',len(K),'overlap sq deg %.4f'%area,'not in catalogue',ua.sum(),ub.sum(),'pairs within 0.8 arcsec:',ok.sum())
    for p,e,s_,sh in zip(pa[ua][ok],D[ok],A[2][ua][ok],A[3][ua][ok]): print('   E %.1f N %.1f shift %.2f S/N %.1f sharp %.2f'%(p[0],p[1],e,s_,sh))
one('decam-1003721-N18','decam-1003722-S3',198.80092,22.69743); one('decam-730194-S14','decam-730195-S14',196.1404,24.14353)

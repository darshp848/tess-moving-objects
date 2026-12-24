from env import *
from search import followup as f
import requests,csv,io
from astropy.io import fits
from astropy.wcs import WCS
from astropy.table import Table
from scipy.ndimage import gaussian_filter,maximum_filter
from scipy.spatial import cKDTree
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,1500,-10,60); m=58658.44; ra,de,L,W=C.middle(m); U=C.at(m); E,N=f.offsets(U,ra,de); c=np.cos(np.radians(de))
r=requests.get('https://api.skymapper.nci.org.au/public/siap/dr4/query',params=dict(POS=f'{ra:.4f},{de:.4f}',SIZE='0.12',FORMAT='image/fits',INTERSECT='center',RESPONSEFORMAT='CSV'),timeout=90); X=[x for x in csv.DictReader(io.StringIO(r.text)) if x['unique_image_id']=='20190624103051-21']; print(len(X),X[:1])
q=requests.get(X[0]['get_fits'] if X[0].get('get_fits','').startswith('http') else X[0]['get_image'],timeout=180); hd=fits.open(io.BytesIO(q.content)); hd.info(); k=next(x for x in hd if x.data is not None); a=np.array(k.data,float); w=WCS(k.header); print({z:k.header.get(z) for z in ('ZPAPPROX','ZEROPOINT','ZPTMAG','FWHM','EXPTIME','DATE-OBS','MJD-OBS','PSFFWHM')}); a-=np.nanmedian(a); G=gaussian_filter(np.nan_to_num(a),2.); sd=1.48*np.median(np.abs(G)); sn=G/sd
yy,xx=np.where((sn==maximum_filter(sn,9))&(sn>4.5)); R,D_=w.all_pix2world(xx,yy,0); e,n=(R-ra)*c*3600,(D_-de)*3600; 
T=[]
for lo in np.arange(ra-.08,ra+.08,.08):
    for dl in (de-.07,de): x=Table.read(io.BytesIO(requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=lo,rahi=lo+.08,declo=dl,dechi=dl+.07),timeout=120).content)); T.append(np.c_[x['ra'],x['dec'],x['flux_g'],x['flux_r']])
T=np.concatenate(T); tr=cKDTree(np.c_[(T[:,0]-ra)*c*3600,(T[:,1]-de)*3600]); d,i=tr.query(np.c_[e,n]); s=sn[yy,xx]; g=(d<1)&(T[i,2]>10)&(T[i,2]<60); k_=np.median(T[i[g],2]/s[g]); print('5-sigma g',22.5-2.5*np.log10(5*k_),'from',g.sum(),'sources',len(T))
near=cKDTree(np.c_[E,N]).query(np.c_[e,n])[0]
for j in np.where(near<15)[0]:
    B=[T[z,2] for z in tr.query_ball_point([e[j],n[j]],1.8)]; b=max(B) if B else 0; print('EN',round(e[j]),round(n[j]),'sn',round(s[j],1),'g',round(22.5-2.5*np.log10(k_*s[j]),2),'near',round(near[j],1),'DR10 g',round(22.5-2.5*np.log10(max(b,1e-3)),2),'<<<' if b<.63 else '')
print('----')
print('5-sigma by SkyMapper zero point', 29.0543)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(12,4))
for (e0,n0),A in zip(((-108,-9),(-134,10),(-103,48)),ax):
    j=np.argmin(np.hypot(e-e0,n-n0)); print('cand',round(R[j],5),round(D_[j],5),[ (round(float(d_),2),np.round(T[z,2:],2)) for d_,z in zip(*tr.query([e[j],n[j]],5))]); A.imshow(a[yy[j]-20:yy[j]+21,xx[j]-20:xx[j]+21],cmap='gray',origin='lower',vmin=-2*np.std(a[abs(a)<100]),vmax=150); A.set_title(f'{e0},{n0} sn {s[j]:.1f}')
fig.savefig('sk.png',dpi=60)

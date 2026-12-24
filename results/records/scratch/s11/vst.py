from env import *
import warnings; warnings.filterwarnings('ignore')
from search import followup as f
from astropy.io import fits
from scipy.spatial import cKDTree
import requests,io
from astropy.table import Table
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,3000,-100,115)
FN={'r':('458',58555.39218,90),'g':('535',58560.38992,100),'u':('898',58581.3477,240)}; T={}
for b,(k,m,ex) in FN.items():
    rr=[]
    for x in fits.open(next((SC/'vst').glob(f'*{k}.fits')))[1:]:
        H=x.header; d=x.data; fl=d['Aper_flux_3']; z=H['MAGZPT']+2.5*np.log10(ex/ (1 if 0 else 1)) if False else H['MAGZPT']
        rr.append(np.c_[np.degrees(d['RA']) if np.nanmax(d['RA'])<7 else d['RA'],np.degrees(d['DEC']) if np.nanmax(np.abs(d['DEC']))<1.7 else d['DEC'],z-2.5*np.log10(np.maximum(fl,1e-3)/ex)-H['APCOR3'],fl/np.maximum(d['Aper_flux_3_err'],1e-6),d['Classification'],d['Statistic'],d['Gaussian_sigma'],d['Ellipticity']])
    T[b]=np.concatenate(rr); print(b,T[b].shape,'mag 5,50,95%',np.percentile(T[b][:,2],[5,50,95]).round(2),'ra',T[b][:,0].min(),T[b][:,0].max())
for b,(k,m,ex) in FN.items():
    ra0,de0,L,W=C.middle(m); U=C.at(m); E,N=f.offsets(U,ra0,de0); c=np.cos(np.radians(de0)); t=T[b]; e,n=((t[:,0]-ra0)*c*3600,(t[:,1]-de0)*3600); tr=cKDTree(np.c_[E,N]); q=tr.query(np.c_[e,n])[0]; k=q<30
    q0=requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=ra0+(E.min()-40)/3600/c,rahi=ra0+(E.max()+40)/3600/c,declo=de0+(N.min()-40)/3600,dechi=de0+(N.max()+40)/3600),timeout=120).content; L10=Table.read(io.BytesIO(q0)); s=1.5
    dc,ic=cKDTree(np.c_[(L10['ra']-ra0)*c*3600,(L10['dec']-de0)*3600]).query(np.c_[e,n]); oth=[cKDTree(np.c_[(T[o][:,0]-ra0)*c*3600,(T[o][:,1]-de0)*3600]).query(np.c_[e,n])[0] for o in T if o!=b]
    print('==',b,'region',round(L,1),round(W,1),'centre',round(ra0,4),round(de0,4),'sources in region',k.sum(),'DR10 rows',len(L10))
    iso=k&(dc>1.); 
    for i in np.where(iso)[0]: print('   ',round(t[i,0],5),round(t[i,1],5),'mag',round(t[i,2],2),'sn',round(t[i,3],1),'class',int(t[i,4]),'stat',round(t[i,5],1),'sig',round(t[i,6],2),'ell',round(t[i,7],2),'EN',round(e[i]),round(n[i]),'near orbit',round(q[i],1),'DR10 sep',round(dc[i],2),'other bands sep',[round(o[i],1) for o in oth])

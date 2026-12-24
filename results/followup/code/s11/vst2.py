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

BR=dict(r=(18.5,22.5),g=(19,23.2),u=(20,24))
for b,(k,m,ex) in FN.items():
    ra0,de0,L,W=C.middle(m); U=C.at(m); E,N=f.offsets(U,ra0,de0); c=np.cos(np.radians(de0)); t=T[b]; e,n=((t[:,0]-ra0)*c*3600,(t[:,1]-de0)*3600); q=cKDTree(np.c_[E,N]).query(np.c_[e,n])[0]; M_=200 if b!='u' else 60
    rows=[]
    for lo in np.arange(ra0+(E.min()-M_)/3600/c,ra0+(E.max()+M_)/3600/c,.08):
      for dl in np.arange(de0+(N.min()-M_)/3600,de0+(N.max()+M_)/3600,.08):
        for _ in range(4):
            try: x=Table.read(io.BytesIO(requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=lo,rahi=lo+.08,declo=dl,dechi=dl+.08),timeout=120).content)); rows.append(np.c_[x['ra'],x['dec'],x['flux_'+('g' if b=='u' else b)]]); break
            except Exception as er: pass
    A=np.concatenate(rows); mg=22.5-2.5*np.log10(np.maximum(A[:,2],1e-3)); tr=cKDTree(np.c_[(A[:,0]-ra0)*c*3600,(A[:,1]-de0)*3600]); out=[]
    # catalogue magnitude offset
    k=(q<M_)&(t[:,2]>BR[b][0])&(t[:,2]<BR[b][1])&(t[:,3]>8)&(t[:,4]!=0)&(t[:,7]<.45)
    print('==',b,'sources tested',k.sum(),'DR10',len(A)); bright=np.array([ (mg[j].min() if len(j) else 99) for j in tr.query_ball_point(np.c_[e,n][k],1.2)]); off=np.median((t[k,2]-bright)[np.abs(t[k,2]-bright)<1]); print('   offset to DR10 mag',round(off,2))
    for i,bb in zip(np.where(k)[0],bright):
        if bb+off>t[i,2]+.6: print('   ',round(t[i,0],5),round(t[i,1],5),'mag',round(t[i,2],2),'class',int(t[i,4]),'stat',round(t[i,5],1),'sig',round(t[i,6],2),'ell',round(t[i,7],2),'EN',round(e[i]),round(n[i]),'near orbit',round(q[i],1),'DR10 mag',round(bb,2))

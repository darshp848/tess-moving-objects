import numpy as np,csv,glob
from astropy.io import fits
pts={'sdss2000':(328.685862,-8.543133),'cfht2001':(329.366396,-7.578175),'sdss2001':(329.227612,-7.619787)}
for n,(r,d) in pts.items():
    for l in('ls-dr10','ls-dr9'):
        T=fits.open(f'dl/cat_{n}_{l}.fits')[1].data; s=np.hypot((T['ra']-r)*np.cos(np.radians(d)),T['dec']-d)*3600
        for i in np.argsort(s)[:4]: print(n,l,'sep %.2f'%s[i],T['type'][i],{b:round(float(22.5-2.5*np.log10(T['flux_'+b][i])),2) if T['flux_'+b][i]>0 else None for b in 'griz' if 'flux_'+b in T.names},'nobs',[int(T['nobs_'+b][i]) for b in 'grz'],'psfdepth5',[round(float(22.5-2.5*np.log10(5/np.sqrt(T['psfdepth_'+b][i]))),2) if T['psfdepth_'+b][i]>0 else None for b in 'griz' if 'psfdepth_'+b in T.names])
        h=fits.open(f'dl/cut_{n}_{l}.fits')[0]; a=h.data; yy,xx=np.indices(a.shape[1:]); 
        from scipy.ndimage import gaussian_filter
        for k in range(a.shape[0]):
            g=gaussian_filter(a[k],1.9); med=np.median(g); sd=1.4826*np.median(abs(g-med)); c=(a.shape[1]-1)/2; rr=np.hypot(xx-c,yy-c)*.262; j=(rr<=1.5); print('   band',k,'max S/N within 1.5\"/1.0\"/at place',round(float(((g-med)/sd)[j].max()),1),round(float(((g-med)/sd)[rr<=1].max()),1),round(float(((g-med)/sd)[rr<=.4].max()),1),'sd',sd, 'zero' if not a[k].any() else '')
    for k in('mean','stack','detection'):
        R=list(csv.DictReader(open(f'dl/ps_{n}_{k}.csv')))
        for q in R:
            ra=q.get('raMean') or q.get('ra'); de=q.get('decMean') or q.get('dec'); 
            if ra: print('  PS1',k,'sep %.2f'%(np.hypot((float(ra)-r)*np.cos(np.radians(d)),float(de)-d)*3600),{x:q[x] for x in('nDetections','gPSFMag','rPSFMag','iPSFMag','gMeanPSFMag','rMeanPSFMag','iMeanPSFMag','obsTime','filterID','psfFlux') if x in q})

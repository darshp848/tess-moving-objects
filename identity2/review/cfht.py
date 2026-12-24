import sys, json, warnings, numpy as np
sys.path.insert(0, sys.argv[1]+'/code')
sys.argv=[sys.argv[0],sys.argv[1]]
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings('ignore')
import importlib.util
R=sys.argv[1]
src=open(R+'/code/measure.py').read().split('out=[]\nfor fn in')[0]
exec(src)
cat=fits.open(R+'/cat/cfht_region.fits')[1].data
rmag=22.5-2.5*np.log10(np.clip(cat['flux_r'],1e-3,None))
ok=(cat['type']=='PSF')&(rmag>16.5)&(rmag<21.5)
cra,cdec=cat['ra'][ok],cat['dec'][ok]
res=[]
for n in ['2229463','2229464','2229465','2229723']:
    f=fits.open(R+f'/img/cfht-{n}.fits.fz'); h0=f[0].header
    mid=h0['MJD-OBS']+h0['EXPTIME']/2/86400
    print(f'== cfht {n} MJD-OBS {h0["MJD-OBS"]} EXPTIME {h0["EXPTIME"]} mid {mid:.7f} MJDEND {h0.get("MJDEND")}')
    for ccd,ra,dec,pmid,psn in places:
        if not ccd.startswith('cfht'): continue
        for hdu in f[1:]:
            img=hdu.data.astype(np.float32); w=WCS(hdu.header)
            x,y=w.all_world2pix(ra,dec,0)
            if not(np.isfinite(x) and 60<x<img.shape[1]-60 and 60<y<img.shape[0]-60): continue
            scale=np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600
            fws,pos=star_fwhm(img,3); fw=float(np.median(fws))
            sra,sdec=w.all_pix2world(pos[:,0],pos[:,1],0)
            # match to catalogue
            cd=np.cos(np.radians(dec))
            dx=(sra[:,None]-cra[None,:])*cd*3600; dy=(sdec[:,None]-cdec[None,:])*3600
            d=np.hypot(dx,dy); j=np.argmin(d,axis=1); i=np.arange(len(sra)); m=d[i,j]<3
            sx,sy=np.median(dx[i,j][m]),np.median(dy[i,j][m])
            d2=np.hypot(dx-sx,dy-sy); j=np.argmin(d2,axis=1); m=d2[i,j]<1.0
            # local linear tie: stars within 4 arcmin of the place
            near=m&(np.hypot(pos[:,0]-x,pos[:,1]-y)*scale<240)
            A=np.c_[np.ones(near.sum()),pos[near,0]-x,pos[near,1]-y]
            ex,_,_,_=np.linalg.lstsq(A,dx[i,j][near],rcond=None); ey,_,_,_=np.linalg.lstsq(A,dy[i,j][near],rcond=None)
            scat=(np.std(dx[i,j][near]-A@ex),np.std(dy[i,j][near]-A@ey))
            # header WCS error at the place is (ex[0],ey[0]): true = header - e
            ra_c=ra+ex[0]/cd/3600; dec_c=dec+ey[0]/3600   # where the stated place sits in header-WCS coordinates
            x2,y2=w.all_world2pix(ra_c,dec_c,0)
            r=measure(img,float(x2),float(y2),fw,scale)
            own=ccd.split()[1].split('-')[0]==n
            if r and 'fx' in r:
                a2,d2_=w.all_pix2world(r['fx'],r['fy'],0); a2-=ex[0]/cd/3600; d2_-=ey[0]/3600
                # refine with linear terms
                a2-=(ex[1]*(r['fx']-x)+ex[2]*(r['fy']-y))/cd/3600 - 0; d2_-=(ey[1]*(r['fx']-x)+ey[2]*(r['fy']-y))/3600
                r['dE']=float((a2-ra)*cd*3600); r['dN']=float((d2_-dec)*3600); r['ra_meas']=float(a2); r['dec_meas']=float(d2_)
                r.update(image='cfht-'+n+'-'+hdu.name,place_of=ccd,own=own,img_mid=mid,stated_mid=pmid,tie_n=int(near.sum()),tie_scatter=[float(s) for s in scat],wcs_shift=[float(ex[0]),float(ey[0])],star_fwhm_px=fw,scale=scale)
                res.append(r)
                print(('OWN  ' if own else 'other'),ccd,hdu.name,f"xy=({x2:.0f},{y2:.0f}) stars FWHM {fw*scale:.2f}\" tie n={near.sum()} scatter {scat[0]:.3f},{scat[1]:.3f} hdrWCS shift {ex[0]:+.2f},{ey[0]:+.2f} | SNplace={r['sn_at_place']:.1f} SNpeak={r['sn_peak']:.1f} dE={r['dE']:+.2f} dN={r['dN']:+.2f} fwhm/star={r['fwhm_px']/fw:.2f} peakpix/noise={r['peak_pix_over_noise']:.1f} npix>2s={r['npix_gt2sig']} peaks>=this in 1':{r['n_peaks_ge_this_in_1arcmin']}", (f"mid diff {(mid-pmid)*86400:+.1f}s author SN {psn:.1f}" if own else ''),flush=True)
json.dump(res,open(R+'/measure_cfht.json','w'),indent=1)

#!/usr/bin/env python3
"""Positions of point sources in single calibrated Dark Energy Camera chips with public programs only:
SExtractor (detection, star-shape fit), PSFEx (star shape), SCAMP (tie to Gaia DR3). They are called as separate programs.
usage: outside.py LIST.csv WORKDIR OUT.json
  LIST.csv: columns id,image,ra,dec  (image = expnum-CCD, e.g. 977061-S25; ra, dec = rough place in degrees)
  WORKDIR holds img/decam-<image>_image.fits, _dq.fits, _iv.fits and the Gaia csv files; missing ones are fetched.
  Programs are looked for in $ASTROMATIC (a bin folder) or in PATH.
Result: one entry per line: nearest detection within RADIUS of the rough place, or a reason why there is none."""
import sys,os,csv,json,subprocess,time,gzip,re,warnings,numpy as np
warnings.filterwarnings('ignore'); from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from astropy.coordinates import get_body_barycentric
HERE=os.path.dirname(os.path.abspath(__file__)); BIN=os.environ.get('ASTROMATIC',''); RADIUS=1.0; PX=.263
def run(name,args,log):
    x=os.path.join(BIN,name) if BIN else name; r=subprocess.run([x]+args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); open(log,'a').write(' '.join([name]+args)+'\n'+r.stdout+'\n')
    if r.returncode: raise RuntimeError(f'{name} ended with {r.returncode}: {r.stdout[-300:]}')
    return r.stdout
UA={'User-Agent':'astro-research-client/1.0'}
def fetch(im,kind,W):
    f=f'{W}/img/decam-{im}_{kind}.fits'
    if os.path.exists(f): return f
    import requests; os.makedirs(W+'/img',exist_ok=True)
    for k in range(4):
        try:
            r=requests.get(f'https://www.legacysurvey.org/viewer/{kind}-data/ls-dr10/decam-{im}',headers=UA,timeout=(20,240))
            if r.status_code==200 and len(r.content)>3000:
                b=r.content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
                if b[:6]==b'SIMPLE': open(f+'.t','wb').write(b); os.replace(f+'.t',f); return f
        except requests.RequestException: pass
        time.sleep(8*(k+1))
    raise RuntimeError(f'{im} {kind}: not served')
def gaia(ra,dec,W,rad=.33):
    f=f'{W}/img/gaia_%.2f_%.2f.csv'%(ra,dec)
    if not os.path.exists(f):
        import requests; q=f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra:.4f},{dec:.4f},{rad}))"
        for k in range(4):
            try:
                r=requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC=500000),headers=UA,timeout=(20,150))
                if r.status_code==200 and r.text.startswith('source_id'): open(f+'.t','w').write(r.text); os.replace(f+'.t',f); break
            except requests.RequestException: pass
            time.sleep(6*(k+1))
    return np.genfromtxt(f,delimiter=',',names=True)
def refcat(G,mjd,f):
    """Gaia DR3 carried to the date (proper motion and parallax), written as a SCAMP reference catalogue"""
    t=Time(mjd,format='mjd',scale='utc'); dt=t.tdb.jyear-2016.; E=get_body_barycentric('earth',t).xyz.to('au').value; k=np.isfinite(G['pmra'])&(G['ruwe']<1.4)&(G['phot_g_mean_mag']<21); G=G[k]; a,d=np.radians(G['ra']),np.radians(G['dec']); p=np.nan_to_num(G['parallax'])
    ra=G['ra']+(G['pmra']*dt+p*(E[0]*np.sin(a)-E[1]*np.cos(a)))/3.6e6/np.cos(d); de=G['dec']+(G['pmdec']*dt+p*(E[0]*np.cos(a)*np.sin(d)+E[1]*np.sin(a)*np.sin(d)-E[2]*np.cos(d)))/3.6e6
    e=np.hypot(np.hypot(G['ra_error'],G['dec_error']),abs(dt)*np.hypot(G['pmra_error'],G['pmdec_error']))/2**.5/3.6e6; n=len(ra); D=lambda nm,v,u='deg',fm='1D':fits.Column(name=nm,format=fm,array=v,unit=u)
    tb=fits.BinTableHDU.from_columns([D('X_WORLD',ra),D('Y_WORLD',de),D('ERRA_WORLD',e,fm='1E'),D('ERRB_WORLD',e,fm='1E'),D('ERRTHETA_WORLD',np.zeros(n),fm='1E'),D('MAG',G['phot_g_mean_mag'],'mag','1E'),D('MAGERR',np.full(n,.01),'mag','1E'),D('OBSDATE',np.full(n,t.jyear),'yr')],name='LDAC_OBJECTS')
    h=fits.Header(); h['EQUINOX']=2000.; h['RADECSYS']='ICRS'; h['CTYPE1']='RA---TAN'; h['CTYPE2']='DEC--TAN'
    fits.HDUList([fits.PrimaryHDU(),ldac_head(h),tb]).writeto(f,overwrite=True); return n
def ldac_head(h):
    s=h.tostring(endcard=True,padding=True); n=len(s)//80; a=np.array([s[i*80:i*80+80] for i in range(n)],dtype='S80').reshape(1,n)
    return fits.BinTableHDU.from_columns([fits.Column(name='Field Header Card',format=f'{80*n}A',dim=f'(80, {n})',array=a)],name='LDAC_IMHEAD')
PAR1='NUMBER X_IMAGE Y_IMAGE FLUX_APER(1) FLUXERR_APER(1) FLUX_RADIUS ELONGATION FLAGS FLAGS_WEIGHT IMAFLAGS_ISO SNR_WIN VIGNET(35,35)'.split()
PAR2='NUMBER X_IMAGE Y_IMAGE XPSF_IMAGE YPSF_IMAGE ERRX2PSF_IMAGE ERRY2PSF_IMAGE ERRXYPSF_IMAGE ERRAPSF_IMAGE ERRBPSF_IMAGE ERRTHETAPSF_IMAGE FLUX_PSF FLUXERR_PSF CHI2_PSF XWIN_IMAGE YWIN_IMAGE ERRX2WIN_IMAGE ERRY2WIN_IMAGE ERRAWIN_IMAGE ERRBWIN_IMAGE ERRTHETAWIN_IMAGE FLUX_AUTO FLUXERR_AUTO MAG_AUTO MAGERR_AUTO FLUX_RADIUS FWHM_IMAGE ELONGATION A_IMAGE B_IMAGE THETA_IMAGE AWIN_IMAGE BWIN_IMAGE SNR_WIN FLAGS FLAGS_WEIGHT IMAFLAGS_ISO'.split()
def chip(im,ra,dec,W,force=False,tag=''):
    """run the three programs on one chip; returns the catalogue, the solution and its scatter"""
    d=f'{W}/ast{tag}/{im}'; os.makedirs(d,exist_ok=True); log=d+'/log.txt'; out=d+'/done.json'
    if force or not os.path.exists(out):
        open(log,'w').close(); H=fits.open(fetch(im,'image',W)); h=H[1].header.copy(); h0=H[0].header; a=H[1].data.astype('f4'); dq=fits.getdata(fetch(im,'dq',W)).astype('i4'); iv=fits.getdata(fetch(im,'iv',W)).astype('f4')
        bad=(dq!=0)&(dq!=7)|~np.isfinite(a)|~(iv>0)       # mask code 7 marks sources seen in one exposure only: moving objects, so it is not masked
        a[~np.isfinite(a)]=0; iv[bad]=0; mjd=h0['MJD-OBS']+(h0['EXPTIME']+1.05)/2/86400
        for k in list(h): 
            if k in('XTENSION','PCOUNT','GCOUNT','EXTNAME','BZERO','BSCALE') or k.startswith('Z'): del h[k]
        h['GAIN']=float(np.mean([h.get('GAINA',4.),h.get('GAINB',4.)])); h['MJD-OBS']=h0['MJD-OBS']; h['EXPTIME']=h0['EXPTIME']; h['FILTER']=h0['FILTER'].split()[0]; h['AIRMASS']=h0.get('AIRMASS',1.) or 1.; h['SATURATE']=min(float(h.get('SATURATE',45000)),45000.)
        fits.PrimaryHDU(a,h).writeto(d+'/im.fits',overwrite=True); fits.PrimaryHDU(iv).writeto(d+'/wt.fits',overwrite=True); fits.PrimaryHDU(dq).writeto(d+'/dq.fits',overwrite=True)
        fw=float(h.get('FWHM',4.)); s=max(2.,min(5.,round(fw*2)/2)); n=2*int(np.ceil(s))+1; g=np.arange(n)-n//2; k=np.exp(-(g[:,None]**2+g[None]**2)/2/(s/2.3548)**2)
        open(d+'/f.conv','w').write('CONV NORM\n'+'\n'.join(' '.join('%.6f'%v for v in r) for r in k)+'\n'); open(d+'/p1.param','w').write('\n'.join(PAR1)+'\n'); open(d+'/p2.param','w').write('\n'.join(PAR2)+'\n')
        base=[d+'/im.fits','-c',HERE+'/conf/sex.conf','-WEIGHT_IMAGE',d+'/wt.fits','-FLAG_IMAGE',d+'/dq.fits','-FILTER_NAME',d+'/f.conv','-SEEING_FWHM','%.3f'%(fw*PX),'-PHOT_APERTURES','%.1f'%(3*fw)]
        run('sex',base+['-CATALOG_NAME',d+'/c1.ldac','-PARAMETERS_NAME',d+'/p1.param','-DETECT_THRESH','5','-ANALYSIS_THRESH','5'],log)
        o=run('psfex',[d+'/c1.ldac','-c',HERE+'/conf/psfex.conf','-XML_NAME',d+'/psfex.xml','-PSF_DIR',d],log)
        # threshold: SExtractor compares the filtered image with the noise of single unfiltered pixels, so 1.5 means S/N 10 to 12 for a star here.
        # S/N 4 at the peak of a star of width s = FWHM/2.3548 behind a filter of the same width is 4/(sqrt(4 pi) s). THRESH=1.5 gives the first run.
        thr=os.environ.get('THRESH') or '%.3f'%(4/(np.sqrt(4*np.pi)*fw/2.3548))
        run('sex',base+['-CATALOG_NAME',d+'/c2.ldac','-PARAMETERS_NAME',d+'/p2.param','-PSF_NAME',d+'/c1.psf','-DETECT_THRESH',thr,'-ANALYSIS_THRESH',thr],log)
        nref=refcat(gaia(ra,dec,W),mjd,d+'/ref.ldac')
        run('scamp',[d+'/c2.ldac','-c',HERE+'/conf/scamp.conf','-ASTREFCAT_NAME',d+'/ref.ldac','-XML_NAME',d+'/scamp.xml'],log)
        x=open(d+'/scamp.xml').read(); hp=fits.getheader(d+'/c1.psf',1)
        def val(name):
            from astropy.io.votable import parse_single_table,parse
            for t in parse(d+'/scamp.xml',verify='ignore').iter_tables():
                if name in t.array.dtype.names: return np.array(t.array[name][0]).tolist()
        r=dict(image=im,mjd_mid=mjd,fwhm_px=fw,psf_stars=int(hp['ACCEPTED']),psf_loaded=int(hp['LOADED']),psf_fwhm=float(hp['PSF_FWHM']),psf_chi2=float(hp['CHI2']),n_ref=val('NDeg_Reference'),sig=val('AstromSigma_Reference'),off=val('AstromOffset_Reference'),chi2=val('Chi2_Reference'),nref_file=nref); json.dump(r,open(out,'w'),default=float)
        for z in ('im','wt','dq'): os.remove(f'{d}/{z}.fits')
    r=json.load(open(out)); c=fits.getdata(d+'/c2.ldac',2); hd=fits.Header.fromstring(re.sub(r'[^\x20-\x7e\n]',' ',open(d+'/c2.head').read()),sep='\n'); w=WCS(hd); return r,c,w
def place(im,ra,dec,W,tag=''):
    r,c,w=chip(im,ra,dec,W,tag=tag); x,y=c['XPSF_IMAGE'],c['YPSF_IMAGE']; a,d=w.all_pix2world(x,y,1); cd=np.cos(np.radians(dec)); s=np.hypot((a-ra)*cd,d-dec)*3600; ok=(c['FLUX_PSF']>0)&(x>0)&(y>0); s=np.where(ok&np.isfinite(s),s,99); k=int(np.argmin(s)); o=dict(image=im,**{z:r[z] for z in('psf_stars','n_ref','sig','fwhm_px','mjd_mid')})
    if s[k]>RADIUS: o['fail']='no detection within %.1f arcsec (nearest %.1f)'%(RADIUS,min(s[k],99)); return o
    J=np.array(w.pixel_scale_matrix)*3600; C=J@np.array([[c['ERRX2PSF_IMAGE'][k],c['ERRXYPSF_IMAGE'][k]],[c['ERRXYPSF_IMAGE'][k],c['ERRY2PSF_IMAGE'][k]]],float)@J.T; cen=np.sqrt(np.diag(C)); n=max(r['n_ref'] or 1,1); lev=np.sqrt(10/max(n,11)); t=np.array(r['sig'])*lev   # 10 terms of the third-degree solution: mean leverage 10/n
    o.update(ra=float(a[k]),dec=float(d[k]),x=float(x[k]-1),y=float(y[k]-1),sep=float(s[k]),cen=cen.tolist(),tie=t.tolist(),err=np.hypot(cen,t).tolist(),flux=float(c['FLUX_PSF'][k]),sn=float(c['FLUX_PSF'][k]/c['FLUXERR_PSF'][k]),chi2=float(c['CHI2_PSF'][k]),flags=int(c['FLAGS'][k]),wflags=int(c['FLAGS_WEIGHT'][k]),imaflags=int(c['IMAFLAGS_ISO'][k]))
    aw,dw=w.all_pix2world(c['XWIN_IMAGE'][k],c['YWIN_IMAGE'][k],1); o.update(ra_win=float(aw),dec_win=float(dw)); return o
if __name__=='__main__':
    L=list(csv.DictReader(open(sys.argv[1]))); W=sys.argv[2]; tag=os.environ.get('TAG',''); out={}
    for l in L:
        t=time.time()
        try: o=place(l['image'],float(l['ra']),float(l['dec']),W,tag)
        except Exception as e: o=dict(image=l['image'],fail='error: '+repr(e)[:300])
        out[l['id']]=o; print(l['id'],l['image'],o.get('fail') or 'S/N %.1f sep %.2f err %.3f %.3f n %s psf* %s'%(o['sn'],o['sep'],*o['err'],o['n_ref'],o['psf_stars']),'%.0fs'%(time.time()-t),flush=True); json.dump(out,open(sys.argv[3],'w'),indent=1)

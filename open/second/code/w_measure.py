"""Object W, CFHT MegaCam cut-outs: every source of S/N 5 or more within 63 arcsec of the rounded place that is not a fixed star.
usage: w_measure.py DIR -> DIR/list.json. Uses the star-shape fit of phot.py."""
import sys,json,numpy as np; import phot; from phot import *; from scipy.ndimage import maximum_filter; from scipy.signal import fftconvolve
D=sys.argv[1]; FLD=dict(a=(14.84,24.37),b=(28.63,35.44),c=(38.03,40.84),d=(38.27,42.0)); PIX=.187
IMG=[(2184196,"a",14.84,24.37),(2184197,"a",14.84,24.37),(2184198,"a",14.84,24.37),(2506865,"b",28.63,35.44),(2770934,"c",38.03,40.84),(2780503,"d",38.28,41.99),(2780758,"d",38.26,42.01)]
class CF(Chip):
    def __init__(s,h,prim,gaia,ps1,ra0,de0,rng):
        s.rng=rng; s.hdr=h.header; s.im=h.data.astype("f4"); s.name=str(prim["MJD-OBS"]); s.t=prim["EXPTIME"]; s.mid=(prim["MJD-OBS"]+prim["MJDEND"])/2; s.band="r"
        s.dq=((s.im<=0)|(s.im>.9*float(prim["SATURATE"]))|~np.isfinite(s.im)).astype("i4"); s.im[~np.isfinite(s.im)]=0; from scipy.ndimage import binary_dilation; s.bad=binary_dilation(s.dq>0,iterations=2)
        b=sep.Background(s.im,mask=s.bad,bw=100,bh=100); s.im-=b.back(); s.rms=float(np.median(b.rms()[::40,::40])); s.wcs=WCS(s.hdr); s.ny,s.nx=s.im.shape
        s.src,s.seg=sep.extract(s.im,1.5,err=s.rms,mask=s.bad,minarea=5,segmentation_map=True,deblend_cont=.005)
        # shift of the header solution by voting (up to 8 arcsec)
        g=[r for r in gaia if r["phot_g_mean_mag"]<20.5]; x,y=s.wcs.all_world2pix([r["ra"] for r in g],[r["dec"] for r in g],0); br=s.src["flux"]>80*s.rms; dx=(s.src["x"][br][None]-x[:,None]).ravel(); dy=(s.src["y"][br][None]-y[:,None]).ravel(); k=(abs(dx)<43)&(abs(dy)<43)
        hh,ex,ey=np.histogram2d(dx[k],dy[k],bins=[np.arange(-44,45,4)]*2); i,j=np.unravel_index(hh.argmax(),hh.shape); q=(abs(dx-ex[i]-2)<4)&(abs(dy-ey[j]-2)<4); s.vote=(int(hh.max()),float(np.median(dx[q])),float(np.median(dy[q]))); s.hdr["CRPIX1"]+=s.vote[1]; s.hdr["CRPIX2"]+=s.vote[2]; s.wcs=WCS(s.hdr)
        s.x0,s.y0=[float(v) for v in s.wcs.all_world2pix(ra0,de0,0)]; s.fwhm=None; s.gaia_tie(gaia); s.build(); s.tie()
        z=[]                                   # zero point: star-shape fits at Pan-STARRS stars (r of the catalog also for the wide gri filter)
        for q in ps1:
            if not (17.5<q["rMeanPSFMag"]<21.3 and abs(q["rMeanPSFMag"]-q["rMeanKronMag"])<.12 and q["nDetections"]>8): continue
            x,y=s.pix(q["raMean"],q["decMean"])
            if not(20<x<s.nx-20 and 20<y<s.ny-20): continue
            f=s.fit(x,y)
            if f and f["okfrac"]==1 and f["f"]>0 and np.hypot(f["x"]-x,f["y"]-y)<2: z.append(q["rMeanPSFMag"]+2.5*np.log10(f["f"]))
        z=np.array(z); s.nzp=len(z); s.zp=float(np.median(z)) if len(z)>3 else np.nan; s.zpscat=float(1.4826*np.median(abs(z-s.zp))) if len(z)>3 else np.nan
if __name__=="__main__":
    out=[]
    for num,fl,ra0,de0 in IMG:
        g=rd(f"{D}/{fl}_gaia.csv"); p=rd(f"{D}/{fl}_ps1.csv"); pr=np.array([q["raMean"] for q in p]); pd=np.array([q["decMean"] for q in p]); nd=np.array([q["nDetections"] for q in p]); ps=[q for q in p if q["nDetections"]>8]
        st=rd(f"{D}/{fl}_stack.csv"); sr=np.array([q["raStack"] for q in st]); sd=np.array([q["decStack"] for q in st]); h=fits.open(f"{D}/{num}.fits")
        PSI={b:fits.open(f"{D}/{fl}_{b}.fits")[0] for b in "ri"}
        for e in h[1:]:
            if min(e.data.shape)<300: continue
            tag=f"{num}-{e.header['EXTNAME']}"; rng=np.random.default_rng(num)
            try: c=CF(e,h[0].header,g,ps,ra0,de0,rng)
            except Exception as ex: print(tag,"failed",ex); continue
            B=c.blanks(min(max(c.x0,300),c.nx-300) if c.nx>600 else c.nx/2,min(max(c.y0,300),c.ny-300),200); sig=rob(c.forced(B)) if len(B)>30 else np.nan
            k=c.psf[::-1,::-1]; w=(~c.bad).astype(float); M=fftconvolve(c.im*w,k,"same")/np.sqrt(np.maximum(fftconvolve(w,k**2,"same"),1e-9)); q=M[(M!=0)&~c.bad]; M/=1.4826*np.median(abs(q-np.median(q)))
            yy,xx=np.mgrid[:c.ny,:c.nx]; near=np.hypot(xx-c.x0,yy-c.y0)*PIX<63; pk=np.argwhere((maximum_filter(M,7)==M)&(M>4.5)&near&~c.bad); res=[]; nfix=0
            print(tag,"mid %.6f"%c.mid,"fwhm %.2f"%(c.fwhm*PIX),"vote",c.vote,"tie",c.ntie,np.round(c.tierms,3),"zp %.2f n %d scatter %.2f"%(c.zp,c.nzp,c.zpscat),"m5 %.2f"%(c.zp-2.5*np.log10(5*sig)),"covered share of circle %.2f"%(near.sum()/(np.pi*(63/PIX)**2)),"peaks",len(pk),flush=True)
            for j,i in pk:
                f=c.fit(i,j)
                if f is None or f["f"]<5*sig: continue
                ra,de=[float(v[0]) for v in c.sky(f["x"],f["y"])]; cd=np.cos(np.radians(de)); d1=np.hypot((pr-ra)*cd,pd-de)*3600; d2=np.hypot((sr-ra)*cd,sd-de)*3600; fixed=(d1[nd>=2].min()<.9) or (len(d2) and d2.min()<.9)
                if fixed: nfix+=1; continue
                wd=c.width(f["x"],f["y"]); mag=c.zp-2.5*np.log10(f["f"]); sp=c.fwhm*PIX/2.35/(f["f"]/sig)*1.3; er=[float(np.sqrt(sp**2+t**2+.02**2)) for t in c.tierms]; v={}
                for b,H_ in PSI.items():
                    im=H_.data.astype(float); X,Y=[int(round(float(t))) for t in WCS(H_.header).all_world2pix(ra,de,0)]; s0=1.4826*np.nanmedian(abs(im-np.nanmedian(im))); 
                    if 8<X<im.shape[1]-8 and 8<Y<im.shape[0]-8: bx=np.array([[np.nanmean(im[y_-2:y_+3,x_-2:x_+3]) for x_ in range(5,im.shape[1]-5,11)] for y_ in range(5,im.shape[0]-5,11)]).ravel(); v[b]=round(float((np.nanmean(im[Y-2:Y+3,X-2:X+3])-np.nanmedian(bx))/(1.4826*np.nanmedian(abs(bx-np.nanmedian(bx))))),1)
                n=int(round(f["x"])),int(round(f["y"])); res.append(dict(image=num,ccd=e.header["EXTNAME"],mid_mjd_utc=round(c.mid,6),ra=round(ra,6),dec=round(de,6),err_as=[round(t,3) for t in er],sn=round(f["f"]/sig,1),mag=round(float(mag),2),mag_err=round(1.0857*sig/f["f"],2),fwhm_star_as=round(c.fwhm*PIX,2),zp_n=c.nzp,zp_scatter=round(c.zpscat,3),width=round(wd,2),ps1_box_sn=v,masked=int(c.bad[max(n[1]-3,0):n[1]+4,max(n[0]-3,0):n[0]+4].sum()),nearest_ps1=round(float(d1[nd>=2].min()),1),off_as=round(float(np.hypot(f["x"]-c.x0,f["y"]-c.y0)*PIX),1)))
            u=[]; [u.append(r) for r in sorted(res,key=lambda r:-r["sn"]) if all(np.hypot((r["ra"]-t["ra"])*np.cos(np.radians(r["dec"])),r["dec"]-t["dec"])*3600>.6 for t in u)]
            print("   fixed",nfix,"left",len(u)); [print("    ",r["ra"],r["dec"],r["err_as"],"sn",r["sn"],"mag",r["mag"],"w",r["width"],"ps1",r["ps1_box_sn"],"mask",r["masked"],"d",r["nearest_ps1"],"off",r["off_as"]) for r in u]; out+=u; img=0
    json.dump(out,open(D+"/list.json","w"),indent=1)

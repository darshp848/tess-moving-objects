"""Object V, Mt Lemmon 1.0 m (I52), 48 images of 60 s: own Gaia tie and zero point per image, common 1.0-arcsec grid, fixed light
taken away with images of the same night at least 28 minutes apart. usage: v_prep.py DIR"""
import sys,glob,csv,numpy as np,sep,warnings; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates
warnings.filterwarnings("ignore"); D=sys.argv[1]; RA0,DE0=127.64,31.55; N=781; H=N//2; PS=1.0
g=list(csv.DictReader(open(D+"/gaia.csv"))); F=lambda k:np.array([float(r[k]) if r[k] else np.nan for r in g]); yr=(59584.3-57388.5)/365.25
pr,pd=np.nan_to_num(F("pmra")),np.nan_to_num(F("pmdec")); ra=F("ra")+pr*yr/3.6e6/np.cos(np.radians(F("dec"))); de=F("dec")+pd*yr/3.6e6; G=F("phot_g_mean_mag"); ok=~(F("ruwe")>1.4)
def tan(ra,de):
    r,d=np.radians(ra-RA0),np.radians(de); d0=np.radians(DE0); c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(r); k=206264.806/c
    return -k*np.cos(d)*np.sin(r),k*(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(r))   # west, north in arcsec
gw,gn=tan(ra,de); yy,xx=np.mgrid[:N,:N]; W_,N_=(xx-H)*PS,(yy-H)*PS; I=[];V=[];info=[]
B=lambda a,b:np.stack([np.ones_like(a),a/400,b/400,(a/400)**2,a*b/160000,(b/400)**2],-1)
for f in sorted(glob.glob(D+"/f*.fits")):
    h=fits.open(f)[0]; im=h.data.astype("f4"); hd=h.header; w=WCS(hd); bad=(im<=0)|(im>50000); b=sep.Background(im,mask=bad,bw=48,bh=48); s=im-b.back(); rms=b.globalrms
    o=sep.extract(s,3,err=rms,minarea=4); x,y,_=sep.winpos(s,o["x"],o["y"],1.3*np.ones(len(o)))
    r_,d_=w.all_pix2world(x,y,0); ow,on=tan(r_,d_); m=ok&(G<19.5)&(G>13.5); q=np.where(m)[0]; dd=np.hypot(ow[None]-gw[q][:,None],on[None]-gn[q][:,None]); j=dd.argmin(1); k=dd.min(1)<2; q,j=q[k],j[k]
    good=(o["flag"][j]==0); q,j=q[good],j[good]; fl,_,_=sep.sum_circle(s,x[j],y[j],3.0); u=np.ones(len(q),bool)
    # map: true (west,north) -> pixel, quadratic
    for it in range(6):
        cx=np.linalg.lstsq(B(gw[q][u],gn[q][u]),x[j][u],rcond=None)[0]; cy=np.linalg.lstsq(B(gw[q][u],gn[q][u]),y[j][u],rcond=None)[0]; e=np.hypot(B(gw[q],gn[q])@cx-x[j],B(gw[q],gn[q])@cy-y[j]); u=e<max(3*np.median(e[u]),.1)
    zz=(G[q]+2.5*np.log10(np.maximum(fl,1)))[u&(G[q]<18.5)]; zp=np.median(zz); X=B(W_,N_)@cx; Y=B(W_,N_)@cy
    sc=10**(-.4*(zp-27)); a=map_coordinates(s,[Y,X],order=3,cval=0)*sc; out=(X<4)|(Y<4)|(X>im.shape[1]-5)|(Y>im.shape[0]-5); mb=map_coordinates(bad.astype("f4"),[Y,X],order=1)>.01
    v=np.full_like(a,(rms*sc)**2); v[out|mb]=np.inf; a[out|mb]=0; I.append(a.astype("f4")); V.append(v.astype("f4"))
    ph=np.median(e[u]); fw=2.3548*np.sqrt(np.median((o["a"]*o["b"])[j][u]))*1.39
    info.append((float(hd["MJD"]),int(u.sum()),ph*1.39/1.18,zp,rms,fw)); print(f[-9:-5],"stars %d tie rms %.3f arcsec zp %.2f sky %.1f width %.2f"%info[-1][1:],flush=True)
I=np.array(I); V=np.array(V); t=np.array([i[0] for i in info]); ref=np.empty_like(I); rv=np.empty_like(I)
full=np.median(np.where(np.isfinite(V),I,np.nan),0) if 0 else np.median(I,0)
for i in range(len(t)):
    s=abs(t-t[i])*1440>=28; w=1/V[s]; A=I[s].copy(); med=np.median(A,0); w[abs(A-med)>4*np.sqrt(V[s]+(0.05*np.abs(med))**2)]=0; sw=w.sum(0); ref[i]=np.where(sw>0,(A*w).sum(0)/np.maximum(sw,1e-20),0); rv[i]=1/np.maximum(sw,1e-20)
Dif=I-ref; VV=V+rv+(0.06*np.clip(ref,0,None))**2+np.clip(ref,0,None)*10**(.4*0)/1.0*0
np.savez(D+"/prep.npz",I=I,D=Dif.astype("f4"),V=np.where(np.isfinite(VV),VV,1e20).astype("f4"),t=t,med=full.astype("f4"),info=np.array(info),gw=gw,gn=gn,G=G)

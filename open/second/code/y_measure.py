"""Object Y, six CFHT images of 60 s with trailed stars: star shape from the stars themselves; all Pan-STARRS sources are fitted together and
taken away; what is left at S/N 4 or more in every image and in the sum is listed. usage: y_measure.py DIR IMGDIR"""
import sys,json,numpy as np,phot; phot.R=20; from phot import *; from w_measure import CF; from scipy.ndimage import maximum_filter; from scipy.signal import fftconvolve; from scipy.sparse import lil_matrix; from scipy.sparse.linalg import lsqr
D,ID=sys.argv[1:3]; RA0,DE0=97.375,.183; PIX=.187; g=rd(D+"/gaia.csv"); P=[]
for l in open(D+"/ps1.tsv"):
    q=l.rstrip("\n").split("\t")
    try: P.append(dict(raMean=float(q[0]),decMean=float(q[1]),nDetections=float(q[2]),**{k:(float(v) if v.strip() else np.nan) for k,v in zip(("gMeanPSFMag","rMeanPSFMag","iMeanPSFMag","rMeanKronMag"),q[3:7])}))
    except Exception: pass
near=[q for q in P if np.hypot(q["raMean"]-RA0,q["decMean"]-DE0)*3600<95]; print("PS1",len(P),"in 95 arcsec",len(near)); C=[]
for n in range(2246747,2246753):
    h=fits.open(f"{ID}/{n}.fits"); e=[x for x in h if x.data is not None and x.data.ndim==2][0]; p=e.header; e.data=e.data.astype("f4"); e.data[:, :0]=0
    c=CF(e,p,g,P,RA0,DE0,np.random.default_rng(n)); c.num=n; k=c.psf; yy,xx=np.mgrid[-R:R+1,-R:R+1]; w=k*(k>0); w/=w.sum(); mx,my=(w*xx).sum(),(w*yy).sum(); m=np.linalg.eigvalsh([[(w*(xx-mx)**2).sum(),(w*(xx-mx)*(yy-my)).sum()],[(w*(xx-mx)*(yy-my)).sum(),(w*(yy-my)**2).sum()]]); c.ax=float(np.sqrt(m[1]/m[0]))
    # common fit of all catalogued sources, two rounds with a small shift to the measured place for the bright ones
    pos=[c.pix(q["raMean"],q["decMean"]) for q in near]; pos=[q for q in pos if 5<q[0]<c.nx-6 and 5<q[1]<c.ny-6]
    for it in range(2):
        H=int(95/PIX)+25; x0,y0=max(int(c.x0)-H,0),max(int(c.y0)-H,0); x1,y1=min(int(c.x0)+H,c.nx),min(int(c.y0)+H,c.ny); W_=x1-x0; A=[];I=[];J=[]
        good=(~c.bad[y0:y1,x0:x1]).ravel()
        for s,(x,y) in enumerate(pos):
            i,j=int(round(x)),int(round(y)); m_=c.model(x,y,i,j,R); a=np.arange(max(j-R,y0),min(j+R+1,y1)); b=np.arange(max(i-R,x0),min(i+R+1,x1)); 
            if len(a)*len(b)==0: continue
            sub=m_[a[0]-j+R:a[-1]-j+R+1,b[0]-i+R:b[-1]-i+R+1]; idx=((a-y0)[:,None]*W_+(b-x0)[None]).ravel(); A.append(sub.ravel()); I.append(idx); J.append(np.full(idx.size,s))
        from scipy.sparse import csr_matrix
        M=csr_matrix((np.concatenate(A),(np.concatenate(I),np.concatenate(J))),shape=(good.size,len(pos))); d=c.im[y0:y1,x0:x1].ravel().astype(float); G=csr_matrix((good.astype(float),(np.arange(good.size),np.arange(good.size))),shape=(good.size,)*2); f=lsqr(G@M,d*good,iter_lim=300)[0]; res=(d-M@f).reshape(y1-y0,x1-x0)
        if it==0:
            new=[]; full=c.im.copy(); full[y0:y1,x0:x1]=res
            for s,(x,y) in enumerate(pos):
                i,j=int(round(x)),int(round(y))
                if f[s]*c.psf.max()>8*c.rms and R<i<c.nx-R-1 and R<j<c.ny-R-1:
                    sv=full[j-R:j+R+1,i-R:i+R+1].copy(); full[j-R:j+R+1,i-R:i+R+1]+=f[s]*c.model(x,y,i,j,R); q=c.fit(x,y,rr=9,im=full); full[j-R:j+R+1,i-R:i+R+1]=sv
                    if q and np.hypot(q["x"]-x,q["y"]-y)<2.5: x,y=q["x"],q["y"]
                new.append((x,y))
            pos=new
    c.res=c.im.copy(); c.res[y0:y1,x0:x1]=res; mod=(M@f).reshape(y1-y0,x1-x0); c.mod=np.zeros_like(c.im); c.mod[y0:y1,x0:x1]=mod
    k=c.psf[::-1,::-1]; w=(~c.bad&(c.mod<25*c.rms)).astype(float); sg2=1/(c.rms**2+np.clip(c.mod,0,None)/1.6+(.04*c.mod)**2); num=fftconvolve(c.res*w*sg2,k,"same"); den=fftconvolve(w*sg2,k**2,"same"); cov=den/(fftconvolve(np.ones_like(w)/c.rms**2,k**2,"same")); s=num/np.sqrt(np.maximum(den,1e-12)); q=s[(cov>.8)]; c.nz=1.4826*np.median(abs(q-np.median(q))); c.s=np.where(cov>.4,s/c.nz,np.nan); c.num_,c.den_=num,den
    c.x0r=(x0,y0,x1,y1); C.append(c); print(n,"mid %.6f"%c.mid,"tie",c.ntie,np.round(c.tierms,3),round(c.tie_err,3),"psf stars",c.npsf,"fwhm %.2f axis ratio %.2f"%(c.fwhm*PIX,c.ax),"zp %.2f n %d scatter %.2f"%(c.zp,c.nzp,c.zpscat),"noise factor %.2f"%c.nz,"5-sigma r %.2f"%(c.zp-2.5*np.log10(5*c.nz/np.sqrt(np.median(den[den>0])))),flush=True)
# search: grid of the sky, every 0.15 arcsec
S=np.arange(-70,70.1,.15); gx,gy=np.meshgrid(S,S); ok=np.hypot(gx,gy)<=70; ra=RA0+gx/3600; de=DE0+gy/3600; st=np.zeros_like(gx); wt=np.zeros_like(gx); per=[]
from scipy.ndimage import map_coordinates
for c in C:
    qx=np.linspace(-70,70,8); X,Y=np.meshgrid(qx,qx); pp=np.array([c.pix(RA0+a/3600,DE0+b/3600) for a,b in zip(X.ravel(),Y.ravel())]); B=lambda a,b:np.stack([np.ones_like(a),a/70,b/70,(a/70)**2,a*b/4900,(b/70)**2],-1); cf=np.linalg.lstsq(B(X.ravel(),Y.ravel()),pp,rcond=None)[0]; T=B(gx,gy)@cf; v=map_coordinates(np.where(np.isfinite(c.s),c.s,-99),[T[...,1],T[...,0]],order=1,cval=-99); per.append(v)
per=np.array(per); per[per<-20]=np.nan; n=np.isfinite(per).sum(0); tot=np.nansum(per,0)/np.sqrt(np.maximum(n,1)); print("share of circle covered by 6 images %.2f, by 4 or more %.2f"%((n[ok]==6).mean(),(n[ok]>=4).mean()))
tot[(n<4)|~ok]=-9; pk=np.argwhere((maximum_filter(tot,7)==tot)&(tot>6)); out=[]
for j,i in sorted(pk.tolist(),key=lambda q:-tot[q[0],q[1]]):
    r0,d0=ra[j,i],de[j,i]; F=[]
    for c in C:
        x,y=c.pix(r0,d0); 
        if not(12<x<c.nx-13 and 12<y<c.ny-13): F.append(None); continue
        try: q=c.fit(x,y,im=c.res)
        except Exception: q=None
        if q is None or np.hypot(q["x"]-x,q["y"]-y)*PIX>.6 or q["f"]<=0: F.append(None); continue
        X,Y=int(round(q["x"])),int(round(q["y"])); a,b=[float(v[0]) for v in c.sky(q["x"],q["y"])]; F.append(dict(image=c.num,ra=a,dec=b,sn=round(float(c.s[Y,X]),1),r=round(float(c.zp-2.5*np.log10(q["f"])),2),width=round(c.width(q["x"],q["y"],im=c.res),2)))
    H=[q for q in F if q]
    if len(H)<4: continue
    a=np.array([(q["ra"],q["dec"]) for q in H]); w=np.array([max(q["sn"],.5) for q in H])**2; mra,mde=(a*w[:,None]).sum(0)/w.sum(); sr,sd=[float(np.sqrt((w*(a[:,k]-m)**2).sum()/w.sum()/max(len(H)-1,1))*3600) for k,m in((0,mra),(1,mde))]
    dp=np.array([np.hypot(q["raMean"]-mra,q["decMean"]-mde)*3600 for q in P]); kk=np.argsort(dp)[:3]
    out.append(dict(ra=round(float(mra),6),dec=round(float(mde),6),err_as=[round(float(np.hypot(sr,.03)),3),round(float(np.hypot(sd,.03)),3)],sn_sum=round(float(tot[j,i]),1),r=round(float(np.average([q["r"] for q in H],weights=w)),2),sn=[q and q["sn"] for q in F],r_each=[q and q["r"] for q in F],width=round(float(np.average([q["width"] for q in H],weights=w)),2),nearest_ps1=[(round(float(dp[t]),2),P[t]["rMeanPSFMag"],P[t]["iMeanPSFMag"]) for t in kk],off_as=round(float(np.hypot(gx[j,i],gy[j,i])),1),each=H))
sel=[o for o in out if sum(1 for v in o["sn"] if v and v>=3)>=5 or min([v or 0 for v in o["sn"]])>=3]
print("peaks",len(pk),"measured",len(out),"in five or more images",len(sel)); [print({k:v for k,v in o.items() if k!="each"}) for o in sel[:40]]
json.dump(dict(mid=float(np.mean([c.mid for c in C])),images=[dict(number=c.num,mid_mjd_utc=round(c.mid,6),tie=c.ntie,tie_rms=c.tierms,tie_err=c.tie_err,zp=c.zp,nzp=c.nzp,zp_scatter=c.zpscat,star_axis_ratio=round(c.ax,2),fwhm_as=round(c.fwhm*PIX,2)) for c in C],sources=out),open(D+"/y.json","w"),indent=1)
import pickle; pickle.dump([(c.num,c.res[slice(*c.x0r[1::2]),slice(*c.x0r[0::2])],c.im[slice(*c.x0r[1::2]),slice(*c.x0r[0::2])],c.x0r) for c in C],open(D+"/res.pkl","wb"))

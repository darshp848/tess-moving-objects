"""Measures one target image and its empty checks. usage: measure.py WORK name  -> WORK/out/name.json and a png"""
import sys,json,os,time,numpy as np
from phot import *; from targets import T; from chips import TARGET,EMPTY
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W,name=sys.argv[1:3]; o,_,band,_,ra0,de0=[t for t in T if t[1]==name][0]; t0=time.time()
rng=np.random.default_rng(20261225); g=rd(f"{W}/cat/{name}_gaia.csv"); ps=rd(f"{W}/cat/{name}_ps1.csv")
if len(g)<100: raise SystemExit("no gaia")
c=Chip(W,*TARGET[name],g,ps,ra0,de0,rng); r=int(np.ceil(1.6*c.fwhm))
# noise from empty places, search on a half-pixel grid within 3.0 arcsec (scaled up for the rounded place)
B=c.blanks(c.x0,c.y0,300); bf=c.forced(B); sig=rob(bf)
pk=[]; px,py=c.pix(ra0,de0); rad=3.5/.263
G=[(px+a,py+b) for a in np.arange(-13,13.1,1) for b in np.arange(-13,13.1,1) if np.hypot(a,b)<=rad]; F=[]
for a,b in G:
    f=c.fit(a,b,free=False); F.append(f["f"]/sig if f else -9)
F=np.array(F); G=np.array(G); used=np.zeros(len(G),bool)
for k in np.argsort(-F):
    if F[k]<3.5 or len(pk)>5: break
    if any(np.hypot(*(G[k]-[p["x"],p["y"]]))<c.fwhm for p in pk) : continue
    q=c.fit(*G[k]); 
    if q is None or any(np.hypot(q["x"]-p["x"],q["y"]-p["y"])<2 for p in pk): continue
    pk.append(dict(x=q["x"],y=q["y"],f=q["f"],sn=q["f"]/sig,sn_grid=float(F[k]),off=float(np.hypot(q["x"]-px,q["y"]-py)*.263)))
out=dict(object=o,name=name,exp=c.exp,ccd=c.ccd,band=c.band,exptime=c.t,mid_mjd_utc=round(c.mid,7),fwhm_as=round(c.fwhm*.263,2),npsf=c.npsf,ntie=c.ntie,tie_rms_as=[round(v,4) for v in c.tierms],tie_err_as=round(c.tie_err,4),zp=c.zp,nzp=c.nzp,zp_err=c.zperr,n_blank=len(B),sigma=sig,blank_mean_over_sig=float(np.mean(bf)/sig),blank_frac_gt3=float(np.mean(bf>3*sig)),m5=float(c.zp-2.5*np.log10(5*sig)),peaks=pk)
if any(p["off"]<=3 for p in pk):
    b=max([p for p in pk if p["off"]<=3],key=lambda p:p["sn"]); x,y,fl=b["x"],b["y"],b["f"]
    ra,de=[float(v[0]) for v in c.sky(x,y)]; im=c.im.copy(); D=[]
    for a,bb in B[:150]:                       # planted copies, same flux, sub-pixel places, one at a time
        i,j=int(round(a)),int(round(bb)); m=c.model(a,bb,i,j,R)
        im[j-R:j+R+1,i-R:i+R+1]=c.im[j-R:j+R+1,i-R:i+R+1]+fl*m
        q=c.fit(a+rng.uniform(-1,1),bb+rng.uniform(-1,1),im=im); wd=c.width(q["x"],q["y"],im=im)
        im[j-R:j+R+1,i-R:i+R+1]=c.im[j-R:j+R+1,i-R:i+R+1]; D.append((q["x"]-a,q["y"]-bb,q["f"]/fl,wd,q["chi2"]/q["n"]))
    D=np.array(D); good=np.hypot(D[:,0],D[:,1])<3; perr=[rob(D[good,0])*.263,rob(D[good,1])*.263]; fs=rob(D[good,2])
    wo=c.width(x,y); ws=[c.width(c.sx[k],c.sy[k]) for k in np.argsort(np.hypot(c.sx-x,c.sy-y))[:40]]
    f0=c.fit(x,y); i,j=int(round(x)),int(round(y)); dq=c.dq[j-r:j+r+1,i-r:i+r+1]; core=c.dq[j-3:j+4,i-3:i+4]
    e=[float(np.sqrt(perr[0]**2+c.tierms[0]**2+c.tie_err**2+.01**2)),float(np.sqrt(perr[1]**2+c.tierms[1]**2+c.tie_err**2+.01**2))]
    d=np.hypot(c.src["x"]-x,c.src["y"]-y); nb=[(round(float(d[k])*.263,2),round(float(c.src["flux"][k]/fl),2)) for k in np.argsort(d)[:6] if d[k]*.263<6]
    near=rd(f"{W}/cat/{name}_near.csv") if os.path.exists(f"{W}/cat/{name}_near.csv") else []
    ns=[dict(sep=round(float(np.hypot((q["ra"]-ra)*np.cos(np.radians(de)),q["dec"]-de)*3600),2),**{k:round(q[k],2) for k in("gmag","rmag","imag","zmag","ndet")}) for q in near]
    mag=float(c.zp-2.5*np.log10(fl)); out.update(ra=round(ra,7),dec=round(de,7),err_as=[round(v,3) for v in e],plant_pos_err_as=[round(v,3) for v in perr],sn=fl/sig,sn_planted=1/fs,plant_recovered=float(good.mean()),plant_flux_median=float(np.median(D[good,2])),mag=round(mag,3),mag_err=round(float(np.hypot(1.0857*fs,c.zperr)),3),
      width=round(wo,2),width_stars=[round(float(v),2) for v in np.percentile(ws,[5,50,95])],width_planted=[round(float(v),2) for v in np.percentile(D[good,3],[2.5,50,97.5])],chi2n=f0["chi2"]/f0["n"],chi2n_planted=[float(v) for v in np.percentile(D[good,4],[2.5,97.5])],masked_core=int((core!=0).sum()),masked_box=int((dq!=0).sum()),dq_values=[int(v) for v in np.unique(dq)],edge_px=float(min(x,y,c.nx-1-x,c.ny-1-y)),x=x,y=y,neighbours=nb,nsc_near=sorted(ns,key=lambda q:q["sep"])[:4])
    ims=[(name[4:]+" "+c.band,c.im,x,y,sig)]; out["empty"]=[]
    col=dict(g=.55,r=0,i=-.2,z=-.3)
    for e_,cc in EMPTY[name]:
        if not os.path.exists(f"{W}/chips/{e_}-{cc}-dq.fits.gz"): continue
        try: k=Chip(W,e_,cc,g,ps,ra,de,rng)
        except Exception as ex: out["empty"].append(dict(exp=e_,ccd=cc,unusable=str(ex)[:80])); continue
        a,b_=k.pix(ra,de); q=k.fit(a,b_,free=False)
        if q is None: out["empty"].append(dict(exp=e_,ccd=cc,off=True)); continue
        Bk=k.blanks(a,b_,200); s_=rob(k.forced(Bk)); best=max((k.fit(a+u,b_+v,free=False)["f"]/s_) for u in(-3,-1.5,0,1.5,3) for v in(-3,-1.5,0,1.5,3))
        mm=mag+(col[k.band]-col[c.band]); ii,jj=int(round(a)),int(round(b_))
        out["empty"].append(dict(exp=e_,ccd=cc,band=k.band,mjd=round(k.mid,4),t=k.t,sn=round(q["f"]/s_,2),best_within_1as=round(best,2),expected_sn=round(10**(-.4*(mm-k.zp))/s_,1),masked_core=int((k.dq[jj-3:jj+4,ii-3:ii+4]!=0).sum())))
        ims.append((f"{e_} {k.band}",k.im,a,b_,s_)); del k
    fig,ax=plt.subplots(1,len(ims),figsize=(2.6*len(ims),2.8))
    for A,(t,I,a,b_,_) in zip(np.atleast_1d(ax),ims):
        i,j=int(round(a)),int(round(b_)); u=I[max(j-30,0):j+31,max(i-30,0):i+31]; sd=rob(u.ravel()); A.imshow(u,origin="lower",cmap="gray",vmin=-2*sd,vmax=6*sd,extent=[max(i-30,0)-.5,max(i-30,0)+u.shape[1]-.5,max(j-30,0)-.5,max(j-30,0)+u.shape[0]-.5]); A.plot([a],[b_],"o",ms=18,mfc="none",mec="r",lw=.5); A.set_title(t,fontsize=7); A.axis("off")
    os.makedirs(W+"/out",exist_ok=True); plt.savefig(f"{W}/out/{name}.png",dpi=70,bbox_inches="tight")
os.makedirs(W+"/out",exist_ok=True); json.dump(out,open(f"{W}/out/{name}.json","w"),indent=1); print(name,"done %.0fs"%(time.time()-t0),flush=True)

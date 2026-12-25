"""Object X, DECam: every source of S/N 5 or more within 62 arcsec of the rounded place that is empty on other nights.
usage: x_measure.py WORK name exp-ccd ref1 ref2 ... -> WORK/x_<name>.json"""
import sys,json; from phot import *; from targets import T; from scipy.ndimage import maximum_filter; from scipy.signal import fftconvolve
W,name=sys.argv[1:3]; ra0,de0=[t[4:6] for t in T if t[1]==name][0]; g=rd(f"{W}/cat/{name}_gaia.csv"); ps=rd(f"{W}/cat/{name}_ps1.csv"); rng=np.random.default_rng(3); PIX=.263
def ch(a):
    e,n=a.split("-"); c=Chip(W,int(e),n,g,ps,ra0,de0,rng); b=c.band+"MeanPSFMag"; z=[]   # zero point with a looser star cut than in phot.py
    P=[r for r in ps if r[b]>0 and abs(r["rMeanPSFMag"]-r["rMeanKronMag"])<.15 and .2<r["gMeanPSFMag"]-r["iMeanPSFMag"]<1.8]; sr,sd=c.sky(c.sx,c.sy); A,D_,M_=[np.array([r[k] for r in P]) for k in("raMean","decMean",b)]
    for i in range(len(sr)):
        q=np.hypot((A-sr[i])*np.cos(np.radians(sd[i])),D_-sd[i])*3600; j=q.argmin()
        if q[j]<.6 and c.sf[i]>0: z.append(M_[j]+2.5*np.log10(c.sf[i]))
    z=np.array(z); c.nzp=len(z)
    if len(z)>4: c.zp=float(np.median(z)); c.zpscat=float(1.4826*np.median(abs(z-c.zp)))
    return c
def mf(c):
    k=c.psf[::-1,::-1]; w=(~c.bad).astype(float); M=fftconvolve(c.im*w,k,"same")/np.sqrt(np.maximum(fftconvolve(w,k**2,"same"),1e-9)); cov=fftconvolve(w,k**2,"same")/(k**2).sum(); q=M[(cov>.9)]; M/=1.4826*np.median(abs(q-np.median(q))); M[cov<.6]=np.nan; return M
def ell(c,x,y):
    r=int(np.ceil(1.6*c.fwhm)); st=c.stamp(x,y,r)
    if st is None: return np.nan,np.nan,np.nan
    a,b,i,j=st; yy,xx=np.mgrid[-r:r+1,-r:r+1]; ok=~b; s0=c.fwhm/2.355
    f=lambda p:((p[0]*np.exp(-.5*(((xx-p[1])*np.cos(p[5])+(yy-p[2])*np.sin(p[5]))/p[3])**2-.5*((-(xx-p[1])*np.sin(p[5])+(yy-p[2])*np.cos(p[5]))/p[4])**2)+p[6]-a)[ok]/c.rms)
    best=None
    for th in(0.,.8,1.6,2.4):
        try: q=least_squares(f,[max(a[r-1:r+2,r-1:r+2].mean(),1e-3),x-i,y-j,s0*1.2,s0*.9,th,0],max_nfev=80)
        except Exception: continue
        if best is None or q.cost<best.cost: best=q
    if best is None: return np.nan,np.nan,np.nan
    s=sorted(abs(best.x[3:5])); return round(float(s[1]/max(s[0],1e-3)),2),round(float(s[1]*2.355*PIX),2),round(float(s[0]*2.355*PIX),2)
c=ch(sys.argv[3]); refs=[]
for a in sys.argv[4:]:
    try: refs.append((a,ch(a)))
    except Exception as e: print(a,"unusable",e)
RM=[(a,k,mf(k)) for a,k in refs]; sig=rob(c.forced(c.blanks(np.clip(c.x0,350,c.nx-350),np.clip(c.y0,350,c.ny-350),200))); M=mf(c); yy,xx=np.mgrid[:c.ny,:c.nx]; near=np.hypot(xx-c.x0,yy-c.y0)*PIX<62
cover=float((near&(np.nan_to_num(M,nan=-99)>-99)).sum()/(np.pi*(62/PIX)**2)); q=np.nan_to_num(M,nan=-99); pk=np.argwhere((maximum_filter(q,5)==q)&(q>4)&near); se=[ell(c,c.sx[k],c.sy[k]) for k in np.argsort(np.hypot(c.sx-c.x0,c.sy-c.y0))[:25]]
head=dict(name=name,exp=c.exp,ccd=c.ccd,band=c.band,t=c.t,mid_mjd_utc=round(c.mid,7),fwhm_as=round(c.fwhm*PIX,2),stars_axis_ratio=round(float(np.median([s[0] for s in se])),2),tie=c.ntie,tie_rms=[round(v,3) for v in c.tierms],zp=round(c.zp,3),nzp=c.nzp,zp_scatter=round(getattr(c,"zpscat",9),3),m5=round(float(c.zp-2.5*np.log10(5*sig)),2),area_covered=round(cover,2),refs=[(a,k.band,round(k.mid,3),k.t) for a,k in refs]); print(json.dumps(head)); out=[]; nfix=0
for j,i in pk:
    f=c.fit(i,j)
    if f is None or f["f"]<4.5*sig: continue
    ra,de=[float(v[0]) for v in c.sky(f["x"],f["y"])]; em=[]
    for a,k,m in RM:
        x,y=k.pix(ra,de); X,Y=int(round(x)),int(round(y))
        if not(6<X<k.nx-7 and 6<Y<k.ny-7) or not np.isfinite(m[Y,X]): continue
        s_=float(np.nanmax(m[Y-2:Y+3,X-2:X+3])); m5=1; em.append((a,k.band,round(float(m[Y,X]),1),round(s_,1)))
    if any(e[2]>=3.5 or e[3]>4 for e in em): nfix+=1; continue
    if any(np.hypot(f["x"]-o["x"],f["y"]-o["y"])<2 for o in out): continue
    I,J=int(round(f["x"])),int(round(f["y"])); sn=f["f"]/sig; pe=1.0*c.fwhm*PIX/2.355/sn*1.25; ax=ell(c,f["x"],f["y"])
    out.append(dict(image=name,ccd=c.ccd,band=c.band,mid_mjd_utc=head["mid_mjd_utc"],ra=round(ra,6),dec=round(de,6),err_as=[round(float(np.sqrt(pe**2+t**2+c.tie_err**2+.02**2)),3) for t in c.tierms],sn=round(sn,1),mag=round(float(c.zp-2.5*np.log10(f["f"])),2),mag_err=round(1.0857/sn,2),width=round(c.width(f["x"],f["y"]),2),axis_ratio=ax[0],fwhm_long_short_as=ax[1:],masked_core=int((c.dq[max(J-3,0):J+4,max(I-3,0):I+4]!=0).sum()),off_as=round(float(np.hypot(f["x"]-c.x0,f["y"]-c.y0)*PIX),1),other_nights=em,nights_empty=len({a for a,*_ in em}),x=round(f["x"],1),y=round(f["y"],1)))
out.sort(key=lambda o:-o["sn"]); print("fixed",nfix,"left",len(out)); [print({k:v for k,v in o.items() if k not in("image","ccd","band","mid_mjd_utc")}) for o in out]
json.dump(dict(head=head,fixed=nfix,sources=out),open(f"{W}/x_{name}.json","w"),indent=1)

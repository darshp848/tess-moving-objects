"""Second round: Bok 2.3 m nights. Stack, single images, width, motion, other nights. See METHOD.md, second round."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
import chk
BOK="--css" not in sys.argv
if BOK: chk.set_bok()
chk.SEM=chk.threading.Semaphore(1)
import night as NN
from night import *
from scipy.optimize import least_squares
RCIRC["peak3"]=1.0
SRC="catalina_bokneosurvey" if BOK else "catalina_lemmon"
def lists(obj):
    J=json.load(open(REPO+f"{obj}_catch.json"))["images"]; rows={r["night"]:r for r in csv.DictReader(open(REPO+f"{obj}_css_places.csv")) if r["source"]==SRC}
    N={}
    for i in J:
        if i["source"]==SRC: N.setdefault(Time(i["jd_mid"],format="jd").iso[:10],[]).append(i)
    return {k:sorted(v,key=lambda i:i["jd_mid"]) for k,v in N.items()},rows
def best(o,x,y,R=1.5):
    """free place: finest S/N maximum within R of the predicted place, then refined with a paraboloid-free fit of place, flux"""
    C=np.arange(-R,R+.01,.15); X,Y=np.meshgrid(C,C); k=np.hypot(X,Y)<=R; X,Y=X[k],Y[k]
    f,s,_=fluxat(o.D,o.W,o.psf,*o.topix(x+X,y+Y)); j=int(np.nanargmax(f/s)); 
    def neg(p):
        f,s,_=fluxat(o.D,o.W,o.psf,*o.topix(np.r_[x+p[0]],np.r_[y+p[1]])); return -(f[0]/s[0])
    r=opt.minimize(neg,[X[j],Y[j]],method="Nelder-Mead",options=dict(xatol=.005,fatol=.001,initial_simplex=[[X[j],Y[j]],[X[j]+.1,Y[j]],[X[j],Y[j]+.1]])); p=r.x
    f,s,_=fluxat(o.D,o.W,o.psf,*o.topix(np.r_[x+p[0]],np.r_[y+p[1]])); return float(p[0]),float(p[1]),float(f[0]),float(s[0])
def width(objs,pl,facs=np.arange(.5,2.001,.01)):
    """chi-square of the stack against the width factor of the star shape; same place for all, flux free"""
    out=[]
    for q in facs:
        n=d=0
        for o,(x,y) in zip(objs,pl):
            f,s,_=fluxat(o.D,o.W,(o.psf[0]*q,o.psf[1]*q,o.psf[2],o.psf[3]),*o.topix(np.r_[x],np.r_[y]),R=8); sc=10**(.4*(25-o.zp)); n+=f[0]*sc/(s[0]*sc)**2; d+=1/(s[0]*sc)**2
        out.append(n*n/d)
    out=np.array(out); j=int(out.argmax()); w=facs[out>out.max()-1]; return float(facs[j]),float(w.min()),float(w.max()),out
def nosub(o,R=None,Rs=None):
    """no other night of the field: measure in the image itself, stars left in"""
    m=np.clip(ndi.gaussian_filter(o.d,1),0,None); m[m<3*o.sky]=0; o.D=o.d.copy(); o.W=np.where(o.bad,0,1/(o.sky**2+m/o.gain)); return o
def linfit(t,x,sx):
    t0=t.mean(); A=np.stack([np.ones_like(t),t-t0],-1); c=np.linalg.lstsq(A,x,rcond=None)[0]; e=sx/np.sqrt(((t-t0)**2).sum()); return c[1],e,float(((x-A@c)**2).sum()/sx**2),float(((x-x.mean())**2).sum()/sx**2)
def do(obj,night,ref=None,G=None,pics=False,maxref=6):
    N,rows=lists(obj); ims=N[night]; near=min(rows,key=lambda k:abs(Time(k).jd-Time(night).jd)); row=rows[near]; G=float(row["G_expected"]); fld=row["field"]
    ra0,dec0=float(row["ra_deg"]),float(row["dec_deg"]); gs=gaia(ra0,dec0)
    ims=[i for i in ims if i["edge_arcsec"]>60]
    O={}
    for k,v in N.items():
        if k==night: continue
        v=[i for i in v if fld in i["product"]]; 
        if ref: v=N[k] if k in ref else []
        if not v: continue
        x,y=tan(np.array([i["ra"] for i in v]),np.array([i["dec"] for i in v]),ra0,dec0)
        if np.hypot(x,y).min()<25: continue
        O[k]=v
    O=dict(sorted(O.items(),key=lambda a:abs(a[1][0]["jd_mid"]-ims[0]["jd_mid"]))[:maxref])
    L={k:[o for o in (load(i,ra0,dec0,gs) for i in v) if o is not None] for k,v in O.items()}; L={k:v for k,v in L.items() if v}
    T=[o for o in (load(i,ra0,dec0,gs) for i in ims) if o is not None]
    print(obj,night,"images",len(T),"reference",{k:len(v) for k,v in L.items()},flush=True)
    noref=not L
    NN.reference,NN.subtract=(lambda v:(None,None),nosub) if noref else (chk.reference,chk.subtract)
    if not T: return
    pl=[tan(o.im["ra"],o.im["dec"],ra0,dec0) for o in T]
    r=analyse(obj,night,T,pl,L,G,1.0); r["field"]=fld; r["no_reference_night"]=noref; r["state"]="Bok" if BOK else "G96"
    # analyse leaves T subtracted with the full reference
    print(short(r),flush=True)
    c=r["scatter_over_formal"]; fe=10**(.4*(25-G)); t=np.array([(o.im["jd_mid"]-ims[0]["jd_mid"])*24 for o in T]); S1=[]
    sh=np.load(WK+f"npz/{obj}_{night}.npz")["sh"]
    # place error from implants of the same brightness as measured, put into the difference images (noise only; scatter of the fitted place)
    rng=np.random.default_rng(5)
    for o,(x,y),tt in zip(T,pl,t):
        sc=10**(.4*(25-o.zp)); f0,s0,_=fluxat(o.D,o.W,o.psf,*o.topix(x+sh[:,0],y+sh[:,1])); c1=rob(f0/s0)
        f,s,_=fluxat(o.D,o.W,o.psf,*o.topix(np.r_[x],np.r_[y])); bx,by,bf,bs=best(o,x,y)
        D0=o.D; er=[]; keep=np.where(np.abs(f0/s0)<3*c1)[0]
        for a in rng.permutation(keep)[:40]:
            px,py=o.topix(np.r_[x+sh[a,0]],np.r_[y+sh[a,1]]); X0,Y0=int(round(px[0])),int(round(py[0]))
            if not(10<X0<o.shape[1]-11 and 10<Y0<o.shape[0]-11): continue
            yy,xx=np.mgrid[Y0-8:Y0+9,X0-8:X0+9]; o.D=D0.copy(); o.D[Y0-8:Y0+9,X0-8:X0+9]+=max(bf,0)*moffat(xx-px[0],yy-py[0],o.psf); e=best(o,x+sh[a,0],y+sh[a,1]); er.append(e[:2])
        o.D=D0; er=np.array(er); se=float(np.sqrt((1.48*np.median(np.abs(er[:,0])))**2/2+(1.48*np.median(np.abs(er[:,1])))**2/2)) if len(er) else None
        cx,cy=o.topix(np.r_[x],np.r_[y]); h=fits.getheader(cut(o.im,ra0,dec0))
        S1.append(dict(utc=Time(o.im["jd_mid"],format="jd").iso[11:19],t_h=float(tt),sn_exact=float(f[0]/s[0]/c1),sn_best=float(bf/bs/c1),offset=[round(bx,2),round(by,2)],place_error=se,G=float(o.zp-2.5*np.log10(bf)) if bf>0 else None,ratio=float(f[0]*sc/fe),ratio_err=float(s[0]*c1*sc/fe),fwhm=o.fwhm,camera_xy=[round(float(cx[0]-h["CRPIX1"]),1),round(float(cy[0]-h["CRPIX2"]),1)]))
        print("  ",S1[-1],flush=True)
    r["single"]=S1; r["visible_in_each"]=all(q["sn_best"]>=4 and np.hypot(*q["offset"])<=.5 for q in S1)
    wf=width(T,pl); r["width_factor"]=wf[:3]; w2=wf[3]/r["scatter_over_formal"]**2; q=np.arange(.5,2.001,.01)[w2>w2.max()-1]; r["width_factor"]=[wf[0],float(q.min()),float(q.max())]
    P=np.array([[x+q["offset"][0],y+q["offset"][1]] for (x,y),q in zip(pl,S1)]); se=float(np.mean([q["place_error"] for q in S1 if q["place_error"]]))
    if len(T)>2:
        m={}
        for n,j,key in (("E",0,"motion_E_arcsec_h"),("N",1,"motion_N_arcsec_h")):
            v,e,c2,c0=linfit(t,P[:,j],se); pr=np.polyfit(t,[p[j] for p in pl],1)[0]; res=P[:,j]-np.array([p[j] for p in pl]); m[n]=dict(rate=float(v),err=float(e),predicted=float(pr),chi2_line=c2,chi2_still=c0,chi2_predicted_rate=float(((res-res.mean())**2).sum()/se**2))
        r["motion"]=m; print("  motion",json.dumps(m),"place error %.3f"%se)
    # S/N for other rates
    mm=np.mean(pl,0); r["rate_sn"]={str(k):float(np.divide(*measure(T,[tuple(mm+k*(np.array(p)-mm)) for p in pl],np.zeros((1,2)))[:2])[0]/c) for k in (-1,0,.5,1,1.5,2)}; print("  width",r["width_factor"],"rate S/N",r["rate_sn"],"visible in each",r["visible_in_each"],flush=True)
    save(r,"round2.json")
    if pics:
        fig,ax=plt.subplots(2,len(T)+1,figsize=(2.4*(len(T)+1),5.1)); a=np.arange(-10,10.01,.3); X,Y=np.meshgrid(a,a)
        for q,(o,(x,y)) in enumerate(zip(T,pl)):
            px,py=o.topix((X+mm[0]).ravel(),(Y+mm[1]).ravel())
            for w,at in enumerate(("d","D")):
                z=ndi.map_coordinates(ndi.gaussian_filter(getattr(o,at),.6),[py,px],order=1).reshape(X.shape); ax[w,q].imshow(z,origin="lower",extent=[-10,10,-10,10],cmap="gray_r",vmin=-1.2*o.sky,vmax=3.5*o.sky); ax[w,q].add_patch(plt.Circle((x-mm[0],y-mm[1]),1.8,fill=False,color="r",lw=.8)); ax[w,q].set_title(S1[q]["utc"]+(" raw" if w==0 else " diff"),fontsize=8); ax[w,q].tick_params(labelsize=6)
        for w,at in enumerate(("d","D")):
            z,sg=stackpic(T,pl,at,half=10,step=.3); ax[w,-1].imshow(ndi.gaussian_filter(z,1),origin="lower",extent=[-10,10,-10,10],cmap="gray_r",vmin=-1.5*sg,vmax=5*sg); ax[w,-1].set_title("stack on motion",fontsize=8); ax[w,-1].tick_params(labelsize=6)
        fig.suptitle(f"{obj} {night} ({r['state']}): fixed sky frame, circle = predicted place; arcsec, east to the right",fontsize=9); fig.tight_layout(); fig.savefig(OUT+f"{obj}_{night}_singles.png",dpi=80); plt.close(fig)
    return r
if __name__=="__main__":
    for a in [x for x in sys.argv[1:] if not x.startswith("--")]:
        q=a.split(":"); t=time.time()
        try: do(q[0],q[1],ref=q[2].split(",") if len(q)>2 and q[2] else None,pics="--pics" in sys.argv)
        except Exception as e:
            import traceback; traceback.print_exc()
        print("  %.0f s"%(time.time()-t),time.strftime("%H:%M:%S",time.gmtime()),flush=True)

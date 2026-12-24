"""One night: subtract, measure at the predicted place, at shifted places, in other nights; pictures. See METHOD.md."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from chk import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs(WK+"png",exist_ok=True); [os.makedirs(WK+q,exist_ok=True) for q in ("npz","npz_v2","png_v2")]
ZP=25.
def stackpic(objs,places,attr="D",half=20,step=0.5):
    a=np.arange(-half,half+.01,step); X,Y=np.meshgrid(a,a); num=0;den=0
    for o,(x,y) in zip(objs,places):
        px,py=o.topix((X+x).ravel(),(Y+y).ravel()); im=getattr(o,attr)*10**(0.4*(ZP-o.zp)); v=o.sky**2*10**(0.8*(ZP-o.zp))
        num=num+ndi.map_coordinates(im,[py,px],order=1).reshape(X.shape)/v; den=den+1/v
    return num/den,1/np.sqrt(den)
def analyse(name,night,T,pl,O,G,Rc,pic=True,empt=True,nempt=3):
    """T: images of the night, pl: place (arcsec) in each, O: dict night->images of reference nights"""
    fe=10**(0.4*(ZP-G)); star=T[0].star
    allref=[o for v in O.values() for o in v]; R,Rs=reference(allref)
    for o in T: subtract(o,R,Rs); o.mod=o.d-o.D
    sh=shifts(); mx=np.mean([p[0] for p in pl]); my=np.mean([p[1] for p in pl])
    q=starok(sh[:,0]+mx,sh[:,1]+my,star); sh=sh[q]
    f0,s0,_,_=measure(T,pl,sh); g=np.isfinite(f0)&(s0<2*np.nanmedian(s0)); sh=sh[g]; f0=f0[g]; s0=s0[g]
    f,s,F,E=measure(T,pl,np.zeros((1,2))); f=f[0]; F=F[:,0]; E=E[:,0]
    scl=rob(f0/s0); med=float(np.median(f0)); sc=scl*s[0]
    r=dict(name=name,night=night,G_expected=G,n_images=len(T),ref_nights={k:len(v) for k,v in O.items()},n_shifted=len(sh))
    r["sn_exact"]=float(f/sc); r["sn_expected"]=float(fe/sc); r["ratio"]=float(f/fe); r["ratio_err"]=float(sc/fe)
    r["G_measured"]=float(ZP-2.5*np.log10(f)) if f>0 else None; r["median_shifted_sn"]=med/sc; r["scatter_over_formal"]=float(scl)
    C=circ(Rc); fc,s_c,_,_=measure(T,pl,C); sn=fc/(scl*s_c); j=int(np.nanargmax(sn)); r["sn_circle"]=float(sn[j]); r["circle_offset"]=[float(v) for v in C[j]]; r["circle_ratio"]=float(fc[j]/fe)
    B=(sh[:,None]+C[None]).reshape(-1,2); fb,sb,_,_=measure(T,pl,B); snb=np.nan_to_num(fb/(scl*sb),nan=-99.).reshape(len(sh),-1).max(1)
    r["n_shifted_circle_as_high"]=int((snb>=r["sn_circle"]).sum()); r["n_shifted_exact_as_high"]=int((f0/s0/scl>=r["sn_exact"]).sum()); r["max_shifted_circle"]=float(snb.max()); r["max_shifted_exact"]=float((f0/s0/scl).max()); r["min_shifted_exact"]=float((f0/s0/scl).min())
    r["images_ratio"]=[float(v/fe) for v in F]; r["images_ratio_err"]=[float(v*scl/fe) for v in E]
    iv=np.where(np.isfinite(F),1/E**2,0); FF=np.nan_to_num(F); lo=[]
    for i in range(len(F)):
        m=np.arange(len(F))!=i
        if iv[m].sum()>0: lo.append(float((FF*iv)[m].sum()/np.sqrt(iv[m].sum())/scl))
    r["leave_one_out_sn"]=lo; r["n_positive"]=int((FF>0).sum())
    d=np.hypot(star[0]-mx,star[1]-my); k=np.argsort(d)[:4]; r["near_gaia"]=[[round(float(d[i]),1),round(float(star[2][i]),1)] for i in k]; r["star_rule"]=bool(starok([mx],[my],star)[0])
    # static light under the place, from the reference
    fm=[];
    for o,(x,y) in zip(T,pl):
        a,b=o.topix(np.r_[x,x+sh[:,0]],np.r_[y,y+sh[:,1]]); v,_,_=fluxat(o.mod,np.ones(o.shape),o.psf,a,b); fm.append((v[0]-np.nanmedian(v[1:]))*10**(0.4*(ZP-o.zp)))
    r["static_light_over_expected"]=float(np.median(fm)/fe)
    r["fwhm"]=float(np.median([o.fwhm for o in T])); r["gaia_rms"]=float(np.median([o.ast_rms or np.nan for o in T])); r["zp_scatter"]=float(np.median([o.zps for o in T])); r["zp"]=[round(o.zp,3) for o in T]
    P=[("before subtraction",*stackpic(T,pl,"d")),("difference",*stackpic(T,pl,"D"))]
    # same place in other nights
    ee={}
    if empt and len(O)>1:
        t=np.array([o.im["jd_mid"] for o in T]); 
        for kb,Lb in list(O.items())[:nempt]:
            rest=[o for k,v in O.items() if k!=kb for o in v]
            if len(rest)<3: continue
            R2,Rs2=reference(rest); 
            for o in Lb: subtract(o,R2,Rs2)
            tb=np.array([o.im["jd_mid"] for o in Lb]); u=tb-tb.mean()+t.mean()
            cx=np.polyfit(t-t.mean(),[p[0] for p in pl],1); cy=np.polyfit(t-t.mean(),[p[1] for p in pl],1)
            pb=[(np.polyval(cx,v-t.mean()),np.polyval(cy,v-t.mean())) for v in u]
            fz,sz,_,_=measure(Lb,pb,sh); ff,ss,_,_=measure(Lb,pb,np.zeros((1,2))); c=rob(fz/sz)
            ee[kb]=[float(ff[0]),float(c*ss[0])]
            if len(P)<3: P.append((f"difference {kb}",*stackpic(Lb,pb,"D")))
        if ee:
            v=np.array(list(ee.values())); w=1/v[:,1]**2
            r["empty_nights"]={k:round(a/b,2) for k,(a,b) in ee.items()}; r["empty_sum_sn"]=float((v[:,0]*w).sum()/np.sqrt(w.sum())); r["empty_sum_ratio"]=[float((v[:,0]*w).sum()/w.sum()/fe),float(1/np.sqrt(w.sum())/fe)]
    r["pass"]=dict(a=r["sn_exact"]>=3,b=r["n_shifted_circle_as_high"]<=0.01*len(sh),c=abs(r["ratio"]-1)<=2*r["ratio_err"],d=(abs(r.get("empty_sum_sn",99))<3),e=(min(lo)>=2 and r["n_positive"]>=3),f=r["star_rule"])
    r["passes_alone"]=all(r["pass"].values()) and len(sh)>=300
    np.savez(WK+("npz_v2" if V2 else "npz")+f"/{name}_{night}.npz",f=f,sc=sc,fe=fe,f0=f0,s0=s0*scl,sh=sh)
    if pic:
        fig,ax=plt.subplots(1,len(P),figsize=(4*len(P),4.2))
        for a_,(tt,im_,sg) in zip(ax,P):
            a_.imshow(ndi.gaussian_filter(im_,1.6),origin="lower",extent=[-20,20,-20,20],cmap="gray_r",vmin=-1.5*sg,vmax=3*sg); a_.add_patch(plt.Circle((0,0),3,fill=False,color="r",lw=.8)); a_.set_title(tt,fontsize=10); a_.set_xlabel("arcsec, east to the right" )
        fig.suptitle(f"{name} {night}: S/N {r['sn_exact']:.1f} at the exact place, expected {r['sn_expected']:.1f}",fontsize=10); fig.tight_layout(); fig.savefig(WK+("png_v2" if V2 else "png")+f"/{name}_{night}.png",dpi=70); plt.close(fig)
    return r
def save(r,fn="nights.json"):
    p=OUT+(fn if not V2 else "v2_"+fn); d=json.load(open(p)) if os.path.exists(p) else {}
    d[r["name"]+"_"+r["night"]]=r; json.dump(d,open(p+".tmp","w"),indent=1); os.replace(p+".tmp",p)
def short(r): 
    return "%s %s S/N %.2f (exp %.2f) A %.2f+-%.2f circle %.2f at %s, shifted as high %d/%d (exact %d, max %.1f) img %s loo %.1f empty %s static %.2f star %s near %s fwhm %.2f gaia %.3f PASS %s %s"%(r["name"],r["night"],r["sn_exact"],r["sn_expected"],r["ratio"],r["ratio_err"],r["sn_circle"],r["circle_offset"],r["n_shifted_circle_as_high"],r["n_shifted"],r["n_shifted_exact_as_high"],r["max_shifted_circle"],[round(v,1) for v in r["images_ratio"]],min(r["leave_one_out_sn"]),round(r.get("empty_sum_sn",99),2),r["static_light_over_expected"],r["star_rule"],r["near_gaia"][:2],r["fwhm"],r["gaia_rms"],r["passes_alone"],"".join(k for k,v in r["pass"].items() if not v))
def run(obj,night,N,maxref=4):
    ra0,dec0,refs,jobs,gs=prepare(obj,night,N,maxref)
    if gs is None: print("no gaia"); return
    if not refs: print(obj,night,"no reference nights"); return
    T=[];O={}
    for i,k in jobs:
        o=load(i,ra0,dec0,gs)
        if o is None: continue
        if k==night: T.append(o)
        else: O.setdefault(k,[]).append(o)
    if len(T)<2 or not O: print(obj,night,"too few images",len(T),len(O)); return
    pl=[tan(o.im["ra"],o.im["dec"],ra0,dec0) for o in T]
    r=analyse(obj,night,T,pl,O,float(N[night]["row"]["G_expected"]),RCIRC[obj]); r["state"]=states(obj).get(night,"?"); r["field"]=N[night]["row"]["field"]
    save(r); print(short(r),flush=True); return r
if __name__=="__main__":
    NN={o:nights(o) for o in ("s17","p4")}
    todo=[]
    for a in sys.argv[1:]:
        if a in ("right","rest"):
            L=[[(o,k) for k in NN[o] if (states(o).get(k)=="right")==(a=="right")] for o in ("s17","p4")]
            m=max(map(len,L)); todo+=[x for i in range(m) for l in L for x in l[i:i+1]]
        else: todo.append(tuple(a.split(":")))
    done=json.load(open(OUT+("v2_" if V2 else "")+"nights.json")) if os.path.exists(OUT+("v2_" if V2 else "")+"nights.json") else {}
    if sys.argv[1] in ("right","rest"): todo=[t for t in todo if t[0]+"_"+t[1] not in done]
    import queue; Q=queue.Queue(2)
    def feed():
        for o,k in todo:
            try: prepare(o,k,NN[o],4)
            except Exception as e: print("prefetch",o,k,repr(e)[:80])
            Q.put((o,k))
        Q.put(None)
    threading.Thread(target=feed,daemon=True).start()
    while True:
        it=Q.get()
        if it is None: break
        o,k=it; N=NN[o]
        if True:
            if sys.argv[1] in ("right","rest"):
                p=OUT+("v2_" if V2 else "")+"nights.json"
                if os.path.exists(p) and o+"_"+k in json.load(open(p)): continue
            t=time.time()
            try: run(o,k,N)
            except Exception as e: print(o,k,"ERROR",repr(e)[:200],flush=True)
            print("  %.0f s"%(time.time()-t),time.strftime("%H:%M:%S",time.gmtime()),flush=True)

"""Round 3: A11 and A14 on Mt Lemmon nights, exact places only. Rule in ROUND3.md. Usage: round3.py plan | run a11|a14 | sum"""
import sys,os; sys.dont_write_bytecode=True; os.environ["CSS_SLOTS"]="4"; os.environ["OMP_NUM_THREADS"]="1"
sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from chk import *
import chk
import css
_g0=S.get
def _g(*a,**k):
    with css.slot(): return _g0(*a,**k)   # shared lock: at most 4 requests from all processes together
S.get=_g; chk.SEM=threading.Semaphore(1)
def plan(o):
    """every third (A11) or second (A14) night of the list, regular 30 s fields only, with at least one other night of the same field"""
    F=[(o+"_css_places.csv","a14_orbit.json",lambda n:True)] if o=="a14" else [("a11_css_places.csv","a11_orbit_start.json",lambda n:n<"2023"),("a11_css_places_step2.csv","a11_orbit_step2.json",lambda n:"2023"<=n<"2024"),("a11_css_places_step3.csv","a11_orbit_step3.json",lambda n:n>="2024")]
    R=[dict(r,orb=b) for f,b,c in F for r in csv.DictReader(open(REPO+f)) if r["source"]=="catalina_lemmon" and c(r["night"])]
    n=lambda r:sum(q["field"]==r["field"] for q in R); G=[r for r in R if r["field"][0]!="u" and n(r)>1 and int(r["images"])>=3]
    return R,G,G[::3 if o=="a11" else 2]
def images(o):
    D={}
    for i in json.load(open(REPO+f"{o}_catch.json"))["images"]:
        if i["source"]=="catalina_lemmon": D.setdefault((Time(i["jd_mid"],format="jd").iso[:10],i["product"].split("_")[-3]),[]).append(i)
    return {k:sorted(v,key=lambda i:i["jd_mid"]) for k,v in D.items()}
def places(orb,jds):
    import eph
    d=json.load(open(REPO+orb)); f=eph.integrate(np.array([d["state"]]),d["epoch"],min(min(jds),d["epoch"]-2)-2,max(max(jds),d["epoch"]+2)+2); ra,de,D,r=eph.sky(f,np.array(jds),"G96",full=True); return ra[0],de[0],D[0],r[0]
def run(o):
    R,G,P=plan(o); I=images(o); p=OUT+f"round3_{o}.json"; Z=json.load(open(p)) if os.path.exists(p) else {}; ns=P[::2]+P[1::2]
    for r in ns:
        key=r["night"]+"_"+r["field"]
        if key in Z: continue
        if time.strftime("%H:%M",time.gmtime())>="18:36": print("time is up"); break
        try:
            t0=time.time(); im=I.get((r["night"],r["field"]))
            if not im: Z[key]=dict(night=r["night"],failed="no images with this date in the list"); continue
            ra,de,D,h=places(r["orb"],[i["jd_mid"] for i in im]); ra0,dec0=float(ra.mean()),float(de.mean()); lx,ly=tan(ra,de,np.array([i["ra"] for i in im]),np.array([i["dec"] for i in im]))
            refs=[]
            for k,v in I.items():
                if k[1]!=r["field"] or k[0]==r["night"]: continue
                x,y=tan(v[0]["ra"],v[0]["dec"],ra0,dec0)
                if np.hypot(x,y)>=25: refs.append(k)
            refs=sorted(refs,key=lambda k:abs(I[k][0]["jd_mid"]-im[0]["jd_mid"]))[:3]
            gs=gaia(ra0,dec0); T=[load(i,ra0,dec0,gs) for i in im]; pl=[tan(a,d,ra0,dec0) for a,d,t in zip(ra,de,T) if t is not None]; T=[t for t in T if t is not None]; L=[x for x in (load(i,ra0,dec0,gs) for k in refs for i in I[k][:4]) if x is not None]
            if len(T)<2 or len(L)<3: Z[key]=dict(night=r["night"],failed=f"too few images: {len(T)} of the night, {len(L)} reference"); json.dump(Z,open(p,"w"),indent=1); print(key,Z[key],flush=True); continue
            dt=[]
            for i in im:
                H=fits.getheader(cut(i,ra0,dec0)); st=[float(q) for q in str(H["ST"]).split(":")]; lst=Time(H["MJD"],format="mjd",scale="utc",location=("-110.789d","32.443d")).sidereal_time("mean").hour; dt.append([round((H["MJD"]+2400000.5-i["jd_mid"])*86400,1),round(((st[0]+st[1]/60+st[2]/3600-lst+12)%24-12)*3600)])
            Rf,Rs=reference(L); [subtract(q,Rf,Rs) for q in T]
            for q in T: q.mod=q.d-q.D
            sh=shifts(); star=T[0].star; sh=sh[starok(sh[:,0],sh[:,1],star)]; f0,s0,_,_=measure(T,pl,sh); ok=np.isfinite(f0)&(s0<2*np.nanmedian(s0)); f0,s0=f0[ok],s0[ok]
            f,s,F,E=measure(T,pl,np.zeros((1,2))); c=rob(f0/s0); fe=10**(.4*(25-float(r["G_expected"]))); d=np.hypot(star[0],star[1]); j=np.argsort(d)[:2]
            sl=np.median([fluxat(q.mod,np.ones(q.shape),q.psf,*q.topix(np.r_[x],np.r_[y]))[0][0]*10**(.4*(25-q.zp)) for q,(x,y) in zip(T,pl)])/fe
            Z[key]=dict(night=r["night"],field=r["field"],orbit=r["orb"],G_expected=float(r["G_expected"]),n_images=len(T),ref_nights=[k[0] for k in refs],sn=float(f[0]/s[0]/c),sn_expected=float(fe/s[0]/c),ratio=float(f[0]/fe),ratio_err=float(s[0]*c/fe),images_ratio=[float(q) for q in F[:,0]/fe],star_rule=bool(starok([0.],[0.],star)[0]),near_gaia=[[round(float(d[q]),1),round(float(star[2][q]),1)] for q in j],static_over_expected=float(sl),n_shifted=len(f0),shifted_as_high=int((f0/s0/c>=f[0]/s[0]/c).sum()),shifted_over5=int((np.abs(f0/s0/c)>5).sum()),scatter_over_formal=float(c),fwhm=float(np.median([q.fwhm for q in T])),gaia_rms=float(np.median([q.ast_rms or np.nan for q in T])),header_minus_list_s_and_sidereal_s=dt[0],place=[ra0,dec0],place_minus_csv=[round(float(q),2) for q in tan(np.interp(np.mean([i["jd_mid"] for i in im]),[i["jd_mid"] for i in im],ra),np.mean(de),float(r["ra_deg"]),float(r["dec_deg"]))],place_minus_list=[round(float(lx.mean()),2),round(float(ly.mean()),2)],r_delta=[float(h[0]),float(D[0])],sec=round(time.time()-t0))
            np.savez(WK+f"npz/r3_{o}_{key}.npz",z=f0/s0/c); json.dump(Z,open(p+".tmp","w"),indent=1); os.replace(p+".tmp",p); q=Z[key]
            print(o,key,"measured",q["sec"],"s",time.strftime("%H:%M:%S",time.gmtime()),"S/N %.1f exp %.1f A %.2f+-%.2f img %s star %s near %s fwhm %.1f as high %d/%d time %s dcsv %s"%(q["sn"],q["sn_expected"],q["ratio"],q["ratio_err"],[round(v,1) for v in q["images_ratio"]],q["star_rule"],q["near_gaia"],q["fwhm"],q["shifted_as_high"],q["n_shifted"],dt[0],q["place_minus_csv"]),flush=True)
        except Exception as e: print(o,key,"ERROR",repr(e)[:200],flush=True); Z[key]=dict(night=r["night"],failed=repr(e)[:150]); json.dump(Z,open(p,"w"),indent=1)
def summ():
    rng=np.random.default_rng(3); out={}
    for o in ("a11","a14"):
        if not os.path.exists(OUT+f"round3_{o}.json"): continue
        Z={k:v for k,v in json.load(open(OUT+f"round3_{o}.json")).items() if "failed" not in v and np.isfinite(v["sn"])}
        for tag,K in (("main: star rule kept",[k for k in sorted(Z) if Z[k]["star_rule"]]),("all nights read",sorted(Z))):
            if not K: continue
            z=np.array([Z[k]["sn"] for k in K]); e=np.array([Z[k]["sn_expected"] for k in K]); X=[np.load(WK+f"npz/r3_{o}_{k}.npz")["z"] for k in K]; n=20000; q=np.sqrt((e**2).sum())
            def sets(fn): return sum(fn(x)[rng.integers(0,len(fn(x)),n)]*ei for x,ei in zip(X,e))/q
            a,b,c=sets(lambda x:x),sets(lambda x:x[np.abs(x)<=5]),sets(lambda x:np.clip(x,-5,5)); sn=(z*e).sum()/q; sc=(np.clip(z,-5,5)*e).sum()/q
            out[o+", "+tag]=dict(nights=len(K),sn=float(sn),sn_expected=float(q),share=float(sn/q),share_err=float(1/q),positive=int((z>0).sum()),A_all_as_high=int((a>=sn).sum()),A_max=float(a.max()),A_scatter=float(rob(a)),B_removed_as_high=int((b>=sn).sum()),B_max=float(b.max()),C_capped_sn=float(sc),C_as_high=int((c>=sc).sum()),C_max=float(c.max()),sets=n,chi2=float(((z-sn/q*e)**2).sum()),reach5=[k for k,v in zip(K,z) if v>=5])
            print(o,tag,json.dumps(out[o+", "+tag]))
    json.dump(out,open(OUT+"round3_sums.json","w"),indent=1)
def motion(o,end):
    """light with other rates: factor on the motion inside the night, exact middle place; cached cutouts; main nights"""
    I=images(o); Z={k:v for k,v in json.load(open(OUT+f"round3_{o}.json")).items() if "failed" not in v and np.isfinite(v["sn"]) and v["star_rule"]}; fac=[-1,0,.5,1,1.5,2]; n=np.zeros(6); d=np.zeros(6); used=[]; pic=0; pw=0
    from night import stackpic, plt
    for k,v in Z.items():
        if time.strftime("%H:%M",time.gmtime())>=end: break
        im=I[(v["night"],v["field"])]; ra0,dec0=v["place"]; gs=gaia(ra0,dec0); ra,de,_,_=places(v["orbit"],[i["jd_mid"] for i in im]); T=[load(i,ra0,dec0,gs) for i in im]; pl=np.array([tan(a,b,ra0,dec0) for a,b,t in zip(ra,de,T) if t is not None]).reshape(-1,2); T=[t for t in T if t is not None]
        L=[x for x in (load(i,ra0,dec0,gs) for r in v["ref_nights"] for i in I[(r,v["field"])][:4]) if x is not None]; R,Rs=reference(L); [subtract(q,R,Rs) for q in T]; m=pl.mean(0); c=v["scatter_over_formal"]; fe=10**(.4*(25-v["G_expected"]))
        for j,q in enumerate(fac):
            f,s,_,_=measure(T,[tuple(m+q*(p-m)) for p in pl],np.zeros((1,2))); w=fe/(s[0]*c)**2; n[j]+=f[0]*w; d[j]+=fe*w
        z,_=stackpic(T,[tuple(p) for p in pl]); w=v["sn_expected"]**2/fe; pic=pic+z*w; pw+=w*fe; used.append(k)
    r=dict(nights=used,rate_factor=fac,sn=[float(q) for q in n/np.sqrt(d)]); print(o,len(used),r["sn"]); json.dump(r,open(OUT+f"round3_motion_{o}.json","w"),indent=1)
    z=ndi.gaussian_filter(pic/pw,1.6); s=rob(z.ravel()); fig,ax=plt.subplots(figsize=(4,4.2)); ax.imshow(z,origin="lower",extent=[-20,20,-20,20],cmap="gray_r",vmin=-4*s,vmax=8*s); ax.add_patch(plt.Circle((0,0),3,fill=False,color="r",lw=.8)); ax.set_title(f"{o}: sum of {len(used)} nights, difference",fontsize=9); fig.savefig(OUT+f"round3_{o}_sum.png",dpi=80)
if __name__=="__main__":
    if sys.argv[1]=="plan":
        for o in ("a11","a14"):
            R,G,P=plan(o); I=images(o); print(o,len(R),len(G),len(P)); print(", ".join(r["night"]+" "+r["field"]+("" if (r["night"],r["field"]) in I else " (not in list!)") for r in P))
            for r in (P[0],P[-1]):
                im=I[(r["night"],r["field"])]; ra,de,D,h=places(r["orb"],[i["jd_mid"] for i in im]); print(r["night"],ra.mean(),de.mean(),r["ra_deg"],r["dec_deg"],"r,delta",h[0],D[0],"G col",r["G_expected"],5*np.log10(h[0]*D[0]))
    elif sys.argv[1]=="run": run(sys.argv[2])
    elif sys.argv[1]=="motion": motion(sys.argv[2],sys.argv[3])
    else: summ()

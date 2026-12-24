"""Round 6: peak 3 on Mt Lemmon nights; copy of round5.py with other inputs, an edge rule, and the run split into two parts. Rule in ROUND6.md. Usage: round6.py plan peak3 | run peak3 0|1 | merge | sum"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from round3 import *
FAC=[-1.,0.,.5,1.,1.5,2.]
def table(o):
    F=[("peak3_css_places.csv","peak3_orbit.json",lambda n:True)]
    R=[dict(r,orb=b) for f,b,c in F for r in csv.DictReader(open(REPO+f)) if r["source"]=="catalina_lemmon" and c(r["night"])]
    n=lambda r:sum(q["field"]==r["field"] for q in R); return R,[r for r in R if r["field"][0]!="u" and n(r)>1 and int(r["images"])>=3]
def keeps(r):
    ra,de=float(r["ra_deg"]),float(r["dec_deg"]); g=gaia(ra,de)
    yr=(Time(r["night"]).jd-2457389.0)/365.25; x,y=tan(g[:,0]+g[:,2]*yr/3.6e6/np.cos(np.radians(g[:,1])),g[:,1]+g[:,3]*yr/3.6e6,ra,de); return bool(starok([0.],[0.],(x,y,g[:,4]))[0])
DONE=("2020-04-19","2020-05-18","2021-04-05","2021-04-18")   # measured in round 2
EDGE=150.
def choose(o):
    """first night of every group of 4 that is far enough from the image edge and from a Gaia star"""
    R,G=table(o); I=images(o); G=[r for r in G if r["night"] not in DONE]; P=[];star=[];edge=[]
    for a in range(0,len(G),4):
        for r in G[a:a+4]:
            im=I.get((r["night"],r["field"]),[]); e=min([i["edge_arcsec"] for i in im],default=-1)
            if len(im)<3 or e<EDGE: edge.append((r["night"],e)); continue
            if keeps(r): r["edge_arcsec"]=e; P.append(r); break
            star.append(r["night"])
    json.dump(dict(all=len(R),usable=len(G),nights=P,star_near=star,edge_near=edge),open(OUT+f"round6_plan_{o}.json","w"),indent=1); print(o,len(R),len(G),len(P),"nights:",", ".join(f"{r['night']} ({r['edge_arcsec']:.0f})" for r in P),"; star near:",", ".join(star),"; edge near:",edge)
def run4(o,part,end="19:19"):
    P=json.load(open(OUT+f"round6_plan_{o}.json"))["nights"]; I=images(o); p=OUT+f"round6_{o}_part{part}.json"; Z=json.load(open(p)) if os.path.exists(p) else {}; chk.SEM=threading.Semaphore(2); ns=(P[::2]+P[1::2])[part::2]
    def prep(r):
        im=I[(r["night"],r["field"])]; ra,de,D,h=places(r["orb"],[i["jd_mid"] for i in im]); ra0,dec0=float(ra.mean()),float(de.mean()); refs=[]
        for k,v in I.items():
            if k[1]!=r["field"] or k[0]==r["night"]: continue
            x,y=tan(v[0]["ra"],v[0]["dec"],ra0,dec0)
            if np.hypot(x,y)>=25: refs.append(k)
        refs=sorted(refs,key=lambda k:abs(I[k][0]["jd_mid"]-im[0]["jd_mid"]))[:3]
        with ThreadPoolExecutor(2) as ex: list(ex.map(lambda i:cut(i,ra0,dec0),list(im)+[i for k in refs for i in I[k][:4]]))
        return im,ra,de,D,h,ra0,dec0,refs,gaia(ra0,dec0)
    pool=ThreadPoolExecutor(1); todo=[r for r in ns if r["night"] not in Z]; fut=[None]*len(todo)
    for a,r in enumerate(todo):
        key=r["night"]
        if time.strftime("%H:%M",time.gmtime())>=end: print("time is up"); break
        try:
            t0=time.time(); f_=fut[a] or pool.submit(prep,r)
            if a+1<len(todo): fut[a+1]=pool.submit(prep,todo[a+1])
            im,ra,de,D,h,ra0,dec0,refs,gs=f_.result(); W_=[load(i,ra0,dec0,gs) for i in im]; jd=[i["jd_mid"] for i,t in zip(im,W_) if t is not None]; pl=np.array([tan(q,d,ra0,dec0) for q,d,t in zip(ra,de,W_) if t is not None],float).reshape(-1,2); T=[t for t in W_ if t is not None]
            L={k:[x for x in (load(i,ra0,dec0,gs) for i in I[k][:4]) if x is not None] for k in refs}; L={k:v for k,v in L.items() if v}; nL=sum(map(len,L.values()))
            if len(T)<2 or nL<3: Z[key]=dict(night=key,failed=f"too few images: {len(T)} of the night, {nL} reference"); json.dump(Z,open(p,"w"),indent=1); print(o,key,Z[key]["failed"],flush=True); continue
            dt=[]
            for i in im:
                c_=cut(i,ra0,dec0)
                if not c_: continue
                H=fits.getheader(c_); st=[float(q) for q in str(H["ST"]).split(":")]; lst=Time(H["MJD"],format="mjd",scale="utc",location=("-110.789d","32.443d")).sidereal_time("mean").hour; dt.append([round((H["MJD"]+2400000.5-i["jd_mid"])*86400,1),round(((st[0]+st[1]/60+st[2]/3600-lst+12)%24-12)*3600)])
            G=float(r["G_expected"]); fe=10**(.4*(25-G)); star=T[0].star; m=pl.mean(0)
            # implants of the expected brightness, moving like the object, 130" to 250" away, before subtraction
            rng=np.random.default_rng(int(key.replace("-",""))); X=rng.uniform(-240,240,(400,2)); q=np.hypot(*X.T); X=X[(q>130)&(q<250)]; X=X[starok(X[:,0],X[:,1],star)]; keep=[]
            for x in X:
                if all(np.hypot(*(x-y))>25 for y in keep): keep.append(x)
            keep=np.array(keep[:25])
            for t,(x,y) in zip(T,pl):
                px,py=t.topix(keep[:,0]+x,keep[:,1]+y); fl=10**(.4*(t.zp-G)); ny,nx=t.shape
                for u,v in zip(px,py):
                    x0,y0=int(round(u)),int(round(v))
                    if 9<x0<nx-10 and 9<y0<ny-10: yy,xx=np.mgrid[y0-8:y0+9,x0-8:x0+9]; t.d[y0-8:y0+9,x0-8:x0+9]+=rng.poisson(fl*moffat(xx-u,yy-v,t.psf)*t.gain)/t.gain
            Rf,Rs=reference([x for v in L.values() for x in v]); [subtract(t,Rf,Rs) for t in T]; pt=[tuple(q) for q in pl]
            sh=shifts(); sh=sh[starok(sh[:,0],sh[:,1],star)]; f0,s0,_,_=measure(T,pt,sh); ok=np.isfinite(f0)&(s0<2*np.nanmedian(s0)); sh,f0,s0=sh[ok],f0[ok],s0[ok]
            f,s,F,E=measure(T,pt,np.zeros((1,2))); c=rob(f0/s0); fi,si,_,_=measure(T,pt,keep); fi=fi[np.isfinite(fi)]/fe
            rate=[];
            for k in FAC: a_,b_,_,_=measure(T,[tuple(m+k*(q-m)) for q in pl],np.zeros((1,2))); rate.append([float(a_[0]/fe),float(b_[0]*c/fe)])
            # what a true source of the expected brightness would give for the other rates
            keepD=[t.D for t in T]; ex=[]
            for t,(x,y) in zip(T,pl): u,v=t.topix(np.r_[x],np.r_[y]); yy,xx=np.mgrid[0:t.shape[0],0:t.shape[1]]; t.D=10**(.4*(t.zp-G))*moffat(xx-u[0],yy-v[0],t.psf)
            for k in FAC: a_,b_,_,_=measure(T,[tuple(m+k*(q-m)) for q in pl],np.zeros((1,2))); ex.append(float(a_[0]/fe))
            for t,q in zip(T,keepD): t.D=q
            # the same sky place in the nearest other night, with the remaining nights as reference
            ctl=None
            kb=next((k for k in L if len(L[k])>=2 and nL-len(L[k])>=3),None)
            if kb:
                B=L[kb]; R2,Rs2=reference([x for k,v in L.items() if k!=kb for x in v]); [subtract(t,R2,Rs2) for t in B]; pb=[pt[min(j,len(pt)-1)] for j in range(len(B))]; g0_,h0,_,_=measure(B,pb,sh); g1_,h1,_,_=measure(B,pb,np.zeros((1,2))); cb=rob(g0_/h0); ctl=[kb[0],float(g1_[0]/fe),float(h1[0]*cb/fe)]
            d=np.hypot(star[0],star[1]); j=np.argsort(d)[:2]
            Z[key]=dict(night=key,field=r["field"],orbit=r["orb"],G_expected=G,n_images=len(T),ref_nights=[k[0] for k in L],sn=float(f[0]/s[0]/c),sn_expected=float(fe/s[0]/c),ratio=float(f[0]/fe),ratio_err=float(s[0]*c/fe),images_ratio=[float(q) for q in F[:,0]/fe],star_rule=bool(starok([0.],[0.],star)[0]),near_gaia=[[round(float(d[q]),1),round(float(star[2][q]),1)] for q in j],n_shifted=len(f0),shifted_as_high=int((f0/s0>=f[0]/s[0]).sum()),scatter_over_formal=float(c),fwhm=float(np.median([t.fwhm for t in T])),gaia_rms=float(np.median([t.ast_rms or np.nan for t in T])),time_check=dt,place=[ra0,dec0],jd_mean=float(np.mean(jd)),r_delta=[float(h[0]),float(D[0])],implants=[int(len(fi)),float(fi.mean()),float(fi.std()/np.sqrt(len(fi)))],rate=rate,rate_model=ex,other_night=ctl,sec=round(time.time()-t0))
            np.savez(WK+f"npz/r6_{o}_{key}.npz",z=f0/s0/c); json.dump(Z,open(p+".tmp","w"),indent=1); os.replace(p+".tmp",p); q=Z[key]
            print(o,key,"measured",q["sec"],"s",time.strftime("%H:%M:%S",time.gmtime()),"S/N %.1f exp %.1f A %.2f+-%.2f img %s star %s near %s fwhm %.1f as high %d/%d impl %s other %s"%(q["sn"],q["sn_expected"],q["ratio"],q["ratio_err"],[round(v,1) for v in q["images_ratio"]],q["star_rule"],q["near_gaia"][0],q["fwhm"],q["shifted_as_high"],q["n_shifted"],np.round(q["implants"],2),ctl and [ctl[0],round(ctl[1]/ctl[2],1)]),flush=True)
        except Exception as e: print(o,key,"ERROR",repr(e)[:200],flush=True); Z[key]=dict(night=key,failed="error in the code: "+repr(e)[:120]); json.dump(Z,open(p,"w"),indent=1)
    os._exit(0)
def sum4():
    rng=np.random.default_rng(6); out={}
    for o in ("peak3",):
        if not os.path.exists(OUT+f"round6_{o}.json"): continue
        Z={k:v for k,v in json.load(open(OUT+f"round6_{o}.json")).items() if "failed" not in v and np.isfinite(v["sn"])}
        S_=[("main: star rule kept",[k for k in sorted(Z) if Z[k]["star_rule"]])]
        if len(S_[0][1])<len(Z): S_.append(("all nights read",sorted(Z)))
        S_+=[("early nights, to December 2022",[k for k in S_[0][1] if k<"2023"]),("late nights, from January 2023",[k for k in S_[0][1] if k>="2023"])]
        for tag,K in S_:
            if not K: continue
            z=np.array([Z[k]["sn"] for k in K]); e=np.array([Z[k]["sn_expected"] for k in K]); X=[np.load(WK+f"npz/r6_{o}_{k}.npz")["z"] for k in K]; n=20000; q=np.sqrt((e**2).sum())
            def sets(fn): return sum(fn(x)[rng.integers(0,len(fn(x)),n)]*ei for x,ei in zip(X,e))/q
            a,b,c=sets(lambda x:x),sets(lambda x:x[np.abs(x)<=5]),sets(lambda x:np.clip(x,-5,5)); sn=(z*e).sum()/q; sc=(np.clip(z,-5,5)*e).sum()/q
            rt=[];md=[]
            for j in range(len(FAC)):
                y=np.array([Z[k]["rate"][j] for k in K]); mo=np.array([Z[k]["rate_model"][j] for k in K]); w=1/y[:,1]**2; rt.append(float((y[:,0]*w).sum()/np.sqrt(w.sum()))); md.append(float((mo*w).sum()/np.sqrt(w.sum())))
            C=np.array([Z[k]["other_night"][1:] for k in K if Z[k]["other_night"]]); iv=1/C[:,1]**2 if len(C) else None; im=np.array([Z[k]["implants"] for k in K])
            sg=lambda u,v:float(np.sign(u*u-v*v)*np.sqrt(abs(u*u-v*v)))
            out[o+", "+tag]=dict(nights=len(K),sn=float(sn),sn_expected=float(q),share=float(sn/q),share_err=float(1/q),positive=int((z>0).sum()),A_as_high=int((a>=sn).sum()),A_max=float(a.max()),B_as_high=int((b>=sn).sum()),B_max=float(b.max()),C_object=float(sc),C_as_high=int((c>=sc).sum()),C_max=float(c.max()),sets=n,chi2=float(((z-sn/q*e)**2).sum()),reach5=[k for k,v in zip(K,z) if v>=5],rate_factor=FAC,rate_sn=rt,rate_sn_model=md,over_still=sg(rt[3],rt[1]),over_still_model=sg(md[3],md[1]),over_reversed=sg(rt[3],rt[0]),over_reversed_model=sg(md[3],md[0]),other_nights=[len(C),float((C[:,0]*iv).sum()/np.sqrt(iv.sum())),float((C[:,0]*iv).sum()/iv.sum()),float(1/np.sqrt(iv.sum()))] if len(C) else None,implants=[int(im[:,0].sum()),float((im[:,1]*im[:,0]).sum()/im[:,0].sum()),float(np.sqrt(((im[:,2]*im[:,0])**2).sum())/im[:,0].sum())])
            print(o,tag,json.dumps(out[o+", "+tag]))
    json.dump(out,open(OUT+"round6_sums.json","w"),indent=1)
if __name__=="__main__":
    if sys.argv[1]=="plan": chk.SEM=threading.Semaphore(2); choose(sys.argv[2])
    elif sys.argv[1]=="run": run4(sys.argv[2],int(sys.argv[3]))
    elif sys.argv[1]=="merge":
        Z={}
        for q in (0,1): f=OUT+f"round6_peak3_part{q}.json"; Z.update(json.load(open(f)) if os.path.exists(f) else {})
        json.dump(Z,open(OUT+"round6_peak3.json","w"),indent=1); print(len(Z),"nights;",{k:v["failed"] for k,v in Z.items() if "failed" in v})
    else: sum4()

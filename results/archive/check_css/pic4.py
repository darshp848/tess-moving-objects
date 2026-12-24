"""After the rule: summed picture around the predicted moving place, without implants; place of the peak. Usage: pic4.py a13|a5 | show"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from round4 import *
GX=np.arange(-20,20.01,1.)
def one(o):
    P=json.load(open(OUT+f"round4_plan_{o}.json"))["nights"]; Z=json.load(open(OUT+f"round4_{o}.json")); I=images(o); out={}; yy,xx=np.meshgrid(GX,GX,indexing="ij"); off=np.c_[xx.ravel(),yy.ravel()]
    fine=np.arange(-3,3.01,.25); fy,fx=np.meshgrid(fine,fine,indexing="ij"); off=np.r_[off,np.c_[fx.ravel(),fy.ravel()]]
    for r in P:
        key=r["night"]; v=Z.get(key,{})
        if "sn" not in v: continue
        im=I[(key,r["field"])]; ra,de,D,h=places(r["orb"],[i["jd_mid"] for i in im]); ra0,dec0=float(ra.mean()),float(de.mean()); gs=gaia(ra0,dec0); W_=[load(i,ra0,dec0,gs) for i in im]; T=[t for t in W_ if t is not None]; pl=[tan(q,d,ra0,dec0) for q,d,t in zip(ra,de,W_) if t is not None]
        ref=[x for k in v["ref_nights"] for x in (load(i,ra0,dec0,gs) for i in I[(k,r["field"])][:4]) if x is not None]; Rf,Rs=reference(ref); [subtract(t,Rf,Rs) for t in T]
        fe=10**(.4*(25-v["G_expected"])); f,s,_,_=measure(T,[(float(a),float(b)) for a,b in pl],off); out[key]=(f/fe,s*v["scatter_over_formal"]/fe); print(o,key,"%.2f"%(np.interp(0,[0],[f[len(GX)**2//2]])/fe),time.strftime("%H:%M:%S",time.gmtime()),flush=True)
        np.savez(WK+f"npz/pic4_{o}.npz",keys=list(out),f=np.array([q[0] for q in out.values()]),s=np.array([q[1] for q in out.values()]))
def show():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(9,4.2),constrained_layout=True); res={}; N=len(GX)
    for a,o in zip(ax,("a13","a5")):
        d=np.load(WK+f"npz/pic4_{o}.npz"); keys=[str(k) for k in d["keys"]]; sets={"all":np.ones(len(keys),bool)}
        if o=="a13": sets["without 2022-01-21"]=np.array([k!="2022-01-21" for k in keys])
        else: sets["start orbit"]=np.array([k<"2021-07" for k in keys]); sets["DECam orbit"]=~sets["start orbit"]
        for tag,m in sets.items():
            f,s=d["f"][m],d["s"][m]; w=np.where(np.isfinite(f)&np.isfinite(s),1/s**2,0); A=(np.nan_to_num(f)*w).sum(0)/w.sum(0); S_=A*np.sqrt(w.sum(0)); big=S_[:N*N].reshape(N,N); fi=S_[N*N:].reshape(25,25); j=np.unravel_index(np.nanargmax(fi),fi.shape); g=np.arange(-3,3.01,.25)
            # place error: where S/N^2 falls by 1 from its peak, one axis at a time
            ex=g[(fi[j[0]]**2>fi.max()**2-1)]; ey=g[(fi[:,j[1]]**2>fi.max()**2-1)]; rr=np.hypot(*np.meshgrid(GX,GX)); 
            res[f"{o} {tag}"]=dict(nights=int(m.sum()),share=float(A[N*N//2]),sn_centre=float(big[N//2,N//2]),sn_peak=float(fi.max()),peak_east=float(g[j[1]]),peak_north=float(g[j[0]]),half_width_E=float(np.ptp(ex)/2),half_width_N=float(np.ptp(ey)/2),highest_beyond_6arcsec=float(np.nanmax(big[rr>6])),lowest=float(np.nanmin(big))); print(o,tag,res[f"{o} {tag}"])
            if tag=="all":
                q=a.imshow(big,origin="lower",extent=[-20.5,20.5,-20.5,20.5],cmap="gray",vmin=-4,vmax=12); a.invert_xaxis(); a.set_title(f"{o.upper()}: {m.sum()} nights, along the predicted path",fontsize=10); a.set_xlabel("east (arcsec)"); a.set_ylabel("north (arcsec)")
                for z in ((6,0,3,0),(-6,0,-3,0),(0,6,0,3),(0,-6,0,-3)): a.plot([z[0],z[2]],[z[1],z[3]],color="tab:orange",lw=1.2)
    fig.colorbar(q,ax=ax,label="S/N"); fig.savefig(OUT+"round4_pictures.png",dpi=100); json.dump(res,open(OUT+"round4_pictures.json","w"),indent=1)
if __name__=="__main__": show() if sys.argv[1]=="show" else one(sys.argv[1])

"""Round 6: summed picture around the predicted moving place, without implants; place of the peak, early and late nights apart. Usage: pic6.py peak3 | show"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from round6 import *
GX=np.arange(-20,20.01,1.)
def one(o):
    P=json.load(open(OUT+f"round6_plan_{o}.json"))["nights"]; Z=json.load(open(OUT+f"round6_{o}.json")); I=images(o); out={}; yy,xx=np.meshgrid(GX,GX,indexing="ij"); off=np.c_[xx.ravel(),yy.ravel()]
    fine=np.arange(-3,3.01,.125); fy,fx=np.meshgrid(fine,fine,indexing="ij"); off=np.r_[off,np.c_[fx.ravel(),fy.ravel()]]
    for r in P:
        key=r["night"]; Z=json.load(open(OUT+f"round6_{o}.json")); v=Z.get(key,{})
        if "sn" not in v: continue
        im=I[(key,r["field"])]; ra,de,D,h=places(r["orb"],[i["jd_mid"] for i in im]); ra0,dec0=float(ra.mean()),float(de.mean()); gs=gaia(ra0,dec0); W_=[load(i,ra0,dec0,gs) for i in im]; T=[t for t in W_ if t is not None]; pl=[tan(q,d,ra0,dec0) for q,d,t in zip(ra,de,W_) if t is not None]
        ref=[x for k in v["ref_nights"] for x in (load(i,ra0,dec0,gs) for i in I[(k,r["field"])][:4]) if x is not None]; Rf,Rs=reference(ref); [subtract(t,Rf,Rs) for t in T]
        fe=10**(.4*(25-v["G_expected"])); f,s,_,_=measure(T,[(float(a),float(b)) for a,b in pl],off); out[key]=(f/fe,s*v["scatter_over_formal"]/fe); print(o,key,"%.2f"%(np.interp(0,[0],[f[len(GX)**2//2]])/fe),time.strftime("%H:%M:%S",time.gmtime()),flush=True)
        np.savez(WK+f"npz/pic6_{o}.npz",keys=list(out),f=np.array([q[0] for q in out.values()]),s=np.array([q[1] for q in out.values()]))
def show():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    d=np.load(WK+"npz/pic6_peak3.npz"); keys=[str(k) for k in d["keys"]]; early=np.array([k<"2023" for k in keys]); sets=[("all nights",np.ones(len(keys),bool)),("early, to December 2022",early),("late, from January 2023",~early)]; N=len(GX); g=np.arange(-3,3.01,.125); M=len(g); fw={k:v["fwhm"] for k,v in json.load(open(OUT+"round6_peak3.json")).items() if "fwhm" in v}
    fig,ax=plt.subplots(1,3,figsize=(12,4),constrained_layout=True); res={}
    for a,(tag,m) in zip(ax,sets):
        if not m.any(): continue
        f,s=d["f"][m],d["s"][m]; w=np.where(np.isfinite(f)&np.isfinite(s),1/s**2,0); A=(np.nan_to_num(f)*w).sum(0)/w.sum(0); S_=A*np.sqrt(w.sum(0)); big=S_[:N*N].reshape(N,N); fi=S_[N*N:].reshape(M,M); j=np.unravel_index(np.nanargmax(fi),fi.shape); rr=np.hypot(*np.meshgrid(GX,GX)); X,Y=np.meshgrid(g,g)
        # parabola through S/N squared within 1 arcsec of the highest point: its top is the place, a fall of 1 the error
        q=np.hypot(X-g[j[1]],Y-g[j[0]])<=1.; x,y,z=X[q],Y[q],np.sign(fi[q])*fi[q]**2; c=np.linalg.lstsq(np.c_[np.ones(len(x)),x,y,x*x,x*y,y*y],z,rcond=None)[0]; H=-np.array([[2*c[3],c[4]],[c[4],2*c[5]]]); p=np.linalg.solve(H,c[1:3]); C=np.linalg.inv(H/2)
        res[tag]=dict(nights=int(m.sum()),first=min(k for k,b in zip(keys,m) if b),last=max(k for k,b in zip(keys,m) if b),share_centre=float(A[N*N//2]),sn_centre=float(big[N//2,N//2]),sn_peak=float(np.nanmax(fi)),peak_east=float(p[0]),peak_north=float(p[1]),err_E=float(np.sqrt(C[0,0])),err_N=float(np.sqrt(C[1,1])),grid_peak=[float(g[j[1]]),float(g[j[0]])],highest_beyond_6arcsec=float(np.nanmax(big[rr>6])),lowest=float(np.nanmin(big))); print(tag,json.dumps(res[tag]))
        im=a.imshow(big,origin="lower",extent=[-20.5,20.5,-20.5,20.5],cmap="gray",vmin=-4,vmax=12); a.invert_xaxis(); a.set_title(f"Peak 3, {tag} ({m.sum()})",fontsize=10); a.set_xlabel("east (arcsec)"); a.set_ylabel("north (arcsec)")
        for z in ((6,0,3,0),(-6,0,-3,0),(0,6,0,3),(0,-6,0,-3)): a.plot([z[0],z[2]],[z[1],z[3]],color="tab:orange",lw=1.2)
    fig.colorbar(im,ax=ax,label="S/N"); fig.savefig(OUT+"round6_pictures.png",dpi=100); json.dump(res,open(OUT+"round6_pictures.json","w"),indent=1)
if __name__=="__main__": show() if sys.argv[1]=="show" else one(sys.argv[1])

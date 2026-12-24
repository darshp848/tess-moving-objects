"""Implant test: sources of known G put in the raw images before subtraction, at clean places away from the object."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
from chk import *
def run(obj,night,G=None,seed=1,verbose=True,moff=(0,0)):
    N=nights(obj); ra0,dec0,refs,jobs,gs=prepare(obj,night,N)
    G=G or float(N[night]["row"]["G_expected"])
    O=[(k,load(i,ra0,dec0,gs)) for i,k in jobs]; O=[(k,o) for k,o in O if o]
    T=[o for k,o in O if k==night]; Rf=[o for k,o in O if k!=night]
    rng=np.random.default_rng(seed); star=T[0].star
    a=np.arange(-190,191,38.); X,Y=np.meshgrid(a,a); X=X.ravel()+rng.uniform(-9,9,X.size); Y=Y.ravel()+rng.uniform(-9,9,Y.size)
    k=starok(X,Y,star)&(np.hypot(X,Y)>25); X=X[k];Y=Y[k]
    pl=[]
    for o in T:
        x,y=tan(o.im["ra"],o.im["dec"],ra0,dec0); pl.append((x,y))
        px,py=o.topix(X+x,Y+y); f=10**(0.4*(o.zp-G)); ny,nx=o.shape
        for a_,b_ in zip(px,py):
            x0,y0=int(round(a_)),int(round(b_)); 
            if 9<x0<nx-10 and 9<y0<ny-10:
                yy,xx=np.mgrid[y0-8:y0+9,x0-8:x0+9]; m=f*moffat(xx-a_,yy-b_,o.psf); o.d[y0-8:y0+9,x0-8:x0+9]+=rng.poisson(m*o.gain)/o.gain
    R,Rs=reference(Rf)
    for o in T: subtract(o,R,Rs)
    # scatter at places far from implants
    sh=shifts(); q=starok(sh[:,0],sh[:,1],star)&(np.hypot(sh[:,0,None]-X,sh[:,1,None]-Y).min(1)>10); sh=sh[q]
    f0,s0,_,_=measure(T,pl,sh); f,s,_,_=measure(T,pl,np.stack([X,Y],-1)); fe=10**(0.4*(25-G))
    g=np.isfinite(f); sc=rob(f0)
    # offsets of best place within the circle
    C=circ(RCIRC[obj]); best=[]
    for x,y in zip(X[g],Y[g]):
        ff,ss,_,_=measure(T,pl,C+[x,y]); j=np.nanargmax(ff/ss); best.append((ff[j]/sc,*C[j]))
    best=np.array(best)
    r=dict(object=obj,night=night,G=G,n=int(g.sum()),ratio_mean=float(np.mean(f[g])/fe),ratio_err=float(np.std(f[g])/fe/np.sqrt(g.sum())),
      sn_mean=float(np.mean(f[g])/sc),sn_expected=float(fe/sc),scatter_over_formal=float(sc/np.median(s0)),n_empty=len(sh),
      circle_sn_median=float(np.median(best[:,0])),offset_rms=float(np.sqrt((best[:,1:]**2).sum(1).mean())),frac_sn_ge3=float(np.mean(f[g]/sc>=3)))
    if verbose: print(json.dumps(r),flush=True)
    return r
if __name__=="__main__":
    out=[]
    for a in sys.argv[1:]:
        o,n=a.split(":")
        for sd in (1,2): out.append(run(o,n,seed=sd))
    p=OUT+"implants.json"; old=json.load(open(p)) if os.path.exists(p) else []
    json.dump(old+out,open(p,"w"),indent=1)

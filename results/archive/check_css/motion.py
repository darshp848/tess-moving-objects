"""Does the light move with the object? Sum over nights for other rates (factor on the motion within the night) and other
offsets of the place. Also a summed picture. Uses the cached cutouts."""
from night import *
def one(obj,night,N,facs,C):
    ra0,dec0,refs,jobs,gs=prepare(obj,night,N); T=[];O=[]
    for i,k in jobs:
        o=load(i,ra0,dec0,gs)
        if o is not None: (T if k==night else O).append(o)
    R,Rs=reference(O); [subtract(o,R,Rs) for o in T]
    pl=np.array([tan(o.im["ra"],o.im["dec"],ra0,dec0) for o in T],float).reshape(len(T),2); m=pl.mean(0)
    out=[]
    for k in facs:
        f,s,_,_=measure(T,[tuple(m+k*(p-m)) for p in pl],np.zeros((1,2))); out.append((f[0],s[0]))
    fc,sc,_,_=measure(T,[tuple(p) for p in pl],C)
    im,sg=stackpic(T,[tuple(p) for p in pl],"D"); em,_=stackpic(T,[tuple(p) for p in pl],"d")
    return np.array(out),fc,sc,im,em
if __name__=="__main__":
    facs=[-2,-1,0,.5,1,1.5,2,3]; a=np.arange(-6,6.01,.5); X,Y=np.meshgrid(a,a); C=np.stack([X.ravel(),Y.ravel()],-1)
    R=json.load(open(OUT+"nights.json")); res=json.load(open(OUT+"motion.json")) if os.path.exists(OUT+"motion.json") else {}
    for obj in sys.argv[1:]:
        N=nights(obj); st=states(obj); num=np.zeros(len(facs));den=np.zeros(len(facs));cn=0;cd=0;I=0;E=0;w0=0;L=[]
        for k in sorted(N):
            r=R.get(obj+"_"+k)
            if not r or st.get(k)!="right" or r["sn_expected"]<1.0: continue
            try: o,fc,sc,im,em=one(obj,k,N,facs,C)
            except Exception as e: print(k,repr(e)[:100]); continue
            c=r["scatter_over_formal"]; fe=10**(0.4*(25-r["G_expected"])); w=fe/(o[:,1]*c)**2; num+=o[:,0]*w; den+=fe*w
            w=fe/(sc*c)**2; cn=cn+np.nan_to_num(fc*w); cd=cd+fe*w; w=fe/(np.median(sc)*c)**2; I=I+im*w; E=E+em*w; w0+=fe*w; L.append(k); print(obj,k,time.strftime("%H:%M:%S",time.gmtime()),flush=True)
        A=num/den; S_=A*np.sqrt(den); M=(cn/cd*np.sqrt(cd)).reshape(X.shape); j=np.unravel_index(M.argmax(),M.shape)
        res[obj]=dict(nights=L,rate_factor=facs,sn=[round(float(v),2) for v in S_],A=[round(float(v),3) for v in A],best_offset=[float(X[j]),float(Y[j])],best_sn=float(M.max()),sn_at_zero=float(M[len(a)//2,len(a)//2]))
        json.dump(res,open(OUT+"motion.json","w"),indent=1); print(obj,res[obj])
        fig,ax=plt.subplots(1,2,figsize=(8,4.3))
        for a_,z,t in zip(ax,(E/w0,I/w0),("before subtraction","difference")):
            q=ndi.gaussian_filter(z,1.6); s=rob(ndi.gaussian_filter(I/w0,1.6).ravel()); a_.imshow(q,origin="lower",extent=[-20,20,-20,20],cmap="gray_r",vmin=-4*s,vmax=10*s); a_.add_patch(plt.Circle((0,0),3,fill=False,color="r",lw=.8)); a_.set_title(t); a_.set_xlabel("arcsec, east to the right")
        fig.suptitle(f"{obj}: weighted sum of {len(L)} nights on the predicted place"); fig.tight_layout(); fig.savefig(OUT+f"{obj}_sum.png",dpi=80); plt.close(fig)

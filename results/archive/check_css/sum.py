"""Sum over nights at the exact predicted place (no search), against shifted sets. See METHOD.md."""
from night import *
def total(obj,keys,rng,nset=20000):
    A=[np.load(WK+("npz_v2" if V2 else "npz")+f"/{obj}_{k}.npz") for k in keys]
    if not A: return None
    f=np.array([float(a["f"]) for a in A]); s=np.array([float(a["sc"]) for a in A]); e=np.array([float(a["fe"]) for a in A])
    w=e/s**2; D=(e*w).sum(); a=(f*w).sum()/D; sa=1/np.sqrt(D)
    # one clean shifted place at random from every night; its S/N scaled to the scatter at the object's place
    Z=np.zeros(nset)
    for x,si,wi in zip(A,s,w): u=x["f0"]/x["s0"]; Z+=u[rng.integers(0,len(u),nset)]*si*wi
    Z=Z/D/sa; z=(f/s); 
    return dict(nights=len(keys),A=round(float(a),3),A_err=round(float(sa),3),sn=round(float(a/sa),2),sn_expected=round(float(1/sa),2),shifted_sets=nset,sets_as_high=int((Z>=a/sa).sum()),shifted_mean=round(float(Z.mean()),2),shifted_scatter=round(rob(Z),2),shifted_max=round(float(Z.max()),2),
        chi2_nights=round(float((((f-a*e)/s)**2).sum()),1),chi2_if_A1=round(float((((f-e)/s)**2).sum()),1),mean_sn=round(float(z.mean()),2),n_positive=int((f>0).sum()),list=list(keys))
if __name__=="__main__":
    R=json.load(open(OUT+("v2_" if V2 else "")+"nights.json")); rng=np.random.default_rng(7); out={}
    for obj in ("s17","p4"):
        st=states(obj); L={k.split("_",1)[1]:v for k,v in R.items() if k.startswith(obj+"_")}
        good=sorted(k for k in L if st.get(k)=="right"); wrong=sorted(k for k in L if st.get(k)=="wrong"); other=sorted(k for k in L if st.get(k) not in("right","wrong"))
        out[obj+" right"]=total(obj,good,rng)
        cl=[k for k in good if L[k]["star_rule"]]; out[obj+" right, place keeps the star rule"]=total(obj,cl,rng)
        if obj=="s17": 
            x=("2020-10-23","2020-11-11"); out["s17 right without 2020-10-23, 2020-11-11"]=total(obj,[k for k in good if k not in x],rng)
            y=x+("2020-10-14",); out["s17 right without those and 2020-10-14"]=total(obj,[k for k in good if k not in y],rng)
        else:
            T="2021-11-04 2022-10-07 2022-11-02 2023-02-10 2023-03-04 2023-09-22 2023-10-21 2024-09-30 2024-10-13".split(); out["p4 the nine named nights"]=total(obj,[k for k in T if k in L],rng); x=("2021-11-04","2022-11-02"); out["p4 star rule, without the two strongest nights"]=total(obj,[k for k in cl if k not in x],rng)
        for y0 in sorted({k[:4] for k in good}): out[f"{obj} right {y0}"]=total(obj,[k for k in cl if k[:4]==y0],rng)
        # observing season by season would split at new year; kept simple: calendar year
        if wrong: out[obj+" right plus the nights labelled wrong, star rule (decided afterwards)"]=total(obj,cl+[k for k in wrong if L[k]["star_rule"]],rng)
        out[obj+" wrong time label (control)"]=total(obj,wrong,rng) if wrong else None
        out[obj+" unclear or not listed"]=total(obj,other,rng) if other else None
    json.dump(out,open(OUT+("v2_" if V2 else "")+"sums.json","w"),indent=1)
    for k,v in out.items():
        if v: print("%-45s n%d A %.2f+-%.2f S/N %.2f exp %.2f sets %d/%d max %.1f chi2 %.1f (A=1 %.1f) mean shifted %.2f"%(k,v["nights"],v["A"],v["A_err"],v["sn"],v["sn_expected"],v["sets_as_high"],v["shifted_sets"],v["shifted_max"],v["chi2_nights"],v["chi2_if_A1"],v["shifted_mean"]))

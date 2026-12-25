"""W: cuts the lists to star-like sources that are not at the same place in the other image of the field, then joins them.
usage: w_link.py de440s.bsp DIR out.json"""
import sys,json,itertools,numpy as np,orbit; from orbit import *
orbit.LOC=EarthLocation.from_geodetic(-155.46888*u.deg,19.82525*u.deg,4204*u.m); D=sys.argv[2]; L=json.load(open(D+"/list.json"))
sep=lambda a,b:np.hypot((a["ra"]-b["ra"])*np.cos(np.radians(a["dec"])),a["dec"]-b["dec"])*3600
for i,a in enumerate(L): a["id"]=i; a["err_as"]=[round(float(np.hypot(e,.04)),3) for e in a["err_as"]]; a["starlike"]=bool(.7<=a["width"]<=1.4 and a["masked"]==0)
by=lambda n:[a for a in L if a["image"]==n]
d1,d2=by(2780503),by(2780758)
for a in d1+d2: a["same_place_other_night"]=any(sep(a,b)<.5 for b in (d2 if a["image"]==2780503 else d1))
# 2017: three images in 4 minutes: a source must be in at least two; the slope is kept
g=[by(n) for n in(2184196,2184197,2184198)]; T=[]
for a in g[1]:
    m=[a]+[min(q,key=lambda b:sep(a,b)) for q in(g[0],g[2]) if min(sep(a,b) for b in q)<.6]
    if len(m)>=2 and all(x["starlike"] for x in m): T.append(sorted(m,key=lambda x:x["mid_mjd_utc"]))
T+=[]; good=lambda a:a["starlike"] and not a.get("same_place_other_night") and max([v for v in a["ps1_box_sn"].values()]+[0])<4
E1=[[a] for a in by(2506865) if good(a)]; E2=[[a] for a in by(2770934) if good(a)]; E3=[[a] for a in d1 if good(a)]; E4=[[a] for a in d2 if good(a)]; T=[t for t in T if all(good(x) for x in t)]
print("star-like, not fixed: 2017",len(T),"2020",len(E1),"Jul 2022",len(E2),"31 Aug",len(E3),"1 Sep",len(E4),"combinations",len(T)*len(E1)*len(E2)*len(E3)*len(E4),flush=True)
def fit(M,p0=None,quick=True):
    F=Fit(sorted(sum(M,[]),key=lambda o:o["mid_mjd_utc"])); best=None
    for d in ((19,) if quick else (5,10,15,19,25,40,70)):
        try: p,*_=F.fit(1/d,prior=True); p,c,C,_=F.fit(None,p0=p)
        except Exception: continue
        if best is None or c<best[1]: best=(p,c,C)
    return F,best
bound=lambda F,p:F.elements(p)["e"]<1

bright=lambda E,lo=21.0,hi=23.0:[a for a in E if lo<=np.mean([x["mag"] for x in a])<=hi]
def test(M,p0=None):
    F=Fit(sorted(sum(M,[]),key=lambda o:o["mid_mjd_utc"])); best=None
    for d in ([None] if p0 is not None else (19,8,45)):
        try:
            if d is None: p,c,C,_=F.fit(None,p0=p0.copy())
            else: p,*_=F.fit(1/d,prior=True); p,c,C,_=F.fit(None,p0=p)
        except Exception: continue
        if best is None or c<best[1]: best=(p,c,C)
        if best[1]<30: break
    return F,best
if __name__=="__main__":
    import time; t0=time.time(); S=[T,E1,E2,E3,E4]; B=[bright(E) for E in S]; print("r 21 to 23:",[len(b) for b in B],"combinations",int(np.prod([len(b) for b in B])))
    for n,b in zip(("2017","2020","Jul22","31Aug","1Sep"),B): print(n,[(a[len(a)//2]["id"],a[0]["ra"],a[0]["dec"],round(float(np.mean([x["mag"] for x in a])),2),a[0]["sn"],a[0]["width"]) for a in b],flush=True)
    R=[]
    for M in itertools.product(*B):
        F,b=test(list(M)); 
        if b is None: continue
        el=F.elements(b[0]); R.append((b[1],[m[len(m)//2]["id"] for m in M],2*len(F.t)-6,el,b,F,M))
    R.sort(key=lambda r:r[0]); print("tested",len(R),"%.0f s"%(time.time()-t0),"best",[(round(r[0],1),r[1],round(r[3]["a"],2),round(r[3]["e"],3),round(r[3]["r_helio"],2)) for r in R[:6]],flush=True)
    r=R[0]; F,(p,c,C)=r[5],r[4]; el=F.elerr(p,C); res=F.res(p); fam=sorted(sum(r[6],[]),key=lambda o:o["mid_mjd_utc"])
    out=dict(best=dict(ids=[[x["id"] for x in m] for m in r[6]],chi2=round(c,2),dof=r[2],chance=float(X2.sf(c,r[2])),epoch=F.t0,elements={k:[round(a,6),round(b,6)] for k,(a,b) in el.items()},residuals=[[o["image"],*np.round(q,3).tolist()] for o,q in zip(fam,res)]),bright_lists=[len(b) for b in B],bright_combinations=len(R),bright_next_best=[(round(q[0],1),q[1]) for q in R[1:5]])
    print(json.dumps(out["best"]),flush=True)
    # exchange one or two of the five nights for any other source of the full lists
    G0=list(r[6]); ex=[]; nt=0
    def pred(p,m): # quick look: how far is the source from the orbit through the others
        return None
    for i in range(5):
        rest=[G0[k] for k in range(5) if k!=i]; Fr,br=test(rest,None if 0 else p)
        out.setdefault("left_out",[]); 
        FF=Fit(G0[i],t0=Fr.t0)
        for a in("r0","d0","o0","n","a","b"): setattr(FF,a,getattr(Fr,a))
        J=[]
        for j in range(6): h=np.sqrt(br[2][j,j])*.05+1e-14; a=br[0].copy(); a[j]+=h; b=br[0].copy(); b[j]-=h; J.append((FF.res(a)-FF.res(b)).ravel()/2/h)
        J=np.array(J).T; V=J@br[2]@J.T; m=FF.res(br[0]).ravel(); q=float(m@np.linalg.solve(V+np.diag((FF.e**2).ravel()),m)); e_=Fr.elements(br[0])
        out["left_out"].append(dict(image=G0[i][0]["image"],miss=np.round(m[:2],2).tolist(),pred_err=np.round(np.sqrt(np.diag(V))[:2],2).tolist(),chance=round(float(X2.sf(q,len(m))),3),chi2_rest=round(br[1],2),a=round(e_["a"],2))); print(out["left_out"][-1],flush=True)
        for m in S[i]:
            if m is G0[i]: continue
            nt+=1; MM=list(G0); MM[i]=m; F2,b2=test(MM,p); ex.append((round(b2[1],1),[x[len(x)//2]["id"] for x in MM],2*len(F2.t)-6))
    ex.sort(); out["one_exchanged"]=dict(tested=nt,best=ex[:5],fit_chance_001=int(sum(X2.sf(q[0],q[2])>.01 for q in ex))); print("one exchanged",out["one_exchanged"],"%.0f s"%(time.time()-t0),flush=True)
    json.dump(out,open(D+"/link.json","w"),indent=1); json.dump(L,open(D+"/list2.json","w"),indent=1)

"""X: which DECam source joins the TESS S31 track, the ZTF places and the Euclid places (ELC000Q)?
usage: x_orbit.py de440s.bsp TRACKS ZTFOBS ELC MEASURED out.json"""
import sys,json,subprocess,itertools,numpy as np,orbit; from orbit import *
tr=[x for x in json.load(open(sys.argv[2])) if x["no"]=="C44"][0]["track"]; SITE=dict(ztf=(-116.8650,33.3563,1712),decam=(-70.80649,-30.16606,2220))
def at(m,s): lo,la,h=SITE[s]; orbit.LOC=EarthLocation.from_geodetic(lo*u.deg,la*u.deg,h*u.m); return orbit.observer(m)
def tess(jds):
    a=["curl","-s","-G","-m","50","https://ssd.jpl.nasa.gov/api/horizons.api","-d","format=text"]
    for k,v in dict(COMMAND="-95",EPHEM_TYPE="VECTORS",CENTER="@0",TLIST=" ".join("%.6f"%j for j in jds),OUT_UNITS="AU-D",REF_PLANE="FRAME",VEC_TABLE="1",CSV_FORMAT="YES").items(): a+=["--data-urlencode",f"{k}='{v}'"]
    t=subprocess.run(a,capture_output=True,text=True).stdout; return [np.array([float(v) for v in l.split(",")[2:5]]) for l in t.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
k=[0,4,8]; jd=[tr["btjd"][i]+2457000 for i in k]; BASE=[(j,tr["ra"][i],tr["dec"][i],10.,10.,x,"S31") for j,i,x in zip(jd,k,tess(jd))]
for m,r,d,e,_ in json.load(open(sys.argv[3])): j,x=at(m,"ztf"); BASE.append((j,r,d,e,e,x,"ZTF"))
L=[l.rstrip("\n") for l in open(sys.argv[4])]; EU=[]
for a,b in zip(L[::2],L[1::2]):
    if "ELC000Q" not in a: continue
    y,mo,dd=int(a[15:19]),int(a[20:22]),float(a[23:32]); t=Time("%04d-%02d-%02d"%(y,mo,int(dd)),scale="utc").mjd+dd%1; q=a[32:44].split(); ra=15*(int(q[0])+int(q[1])/60+float(q[2])/3600); s=a[44:56]; w=s[1:].split(); de=(-1 if s[0]=="-" else 1)*(int(w[0])+int(w[1])/60+float(w[2])/3600)
    o=np.array([float(v.replace(" ","")) for v in (b[34:45],b[46:57],b[58:69])]); tt=Time(t,format="mjd",scale="utc").tdb.jd; EU.append((tt,ra,de,.1,.1,(K[0,3].compute(tt)+K[3,399].compute(tt))/AU+o,"Euclid"))
print("base",len(BASE),"Euclid",len(EU),EU[0][:3],np.linalg.norm(EU[0][5]-(K[0,3].compute(EU[0][0])+K[3,399].compute(EU[0][0]))/AU)); nE=len(EU); EU=[EU[i] for i in np.unique(np.linspace(0,nE-1,10).astype(int))]
S=[im["sources"] for im in json.load(open(sys.argv[5]))["images"]]
def pt(s): j,x=at(s["mid_mjd_utc"],"decam"); return (j,s["ra"],s["dec"],max(s["err_as"][0],.05),max(s["err_as"][1],.05),x,"DECam")
def mk(Lx):
    Lx=sorted(Lx,key=lambda q:q[0]); F=object.__new__(Fit); F.O=Lx; F.ra=np.radians([q[1] for q in Lx]); F.de=np.radians([q[2] for q in Lx]); F.e=np.array([[q[3],q[4]] for q in Lx]); F.t=np.array([q[0] for q in Lx]); F.obs=np.array([q[5] for q in Lx]); i=len(BASE)//2; i=min(range(len(Lx)),key=lambda n:abs(Lx[n][0]-2459170))
    F.t0=float(F.t[i]); F.r0,F.d0=F.ra[i],F.de[i]; F.o0=F.obs[i]; c,s=np.cos,np.sin; F.n=np.array([c(F.d0)*c(F.r0),c(F.d0)*s(F.r0),s(F.d0)]); F.a=np.array([-s(F.r0),c(F.r0),0]); F.b=np.cross(F.n,F.a); return F
def solve(Lx,p0=None):
    F=mk(Lx); best=None
    for d in([None] if p0 is not None else (4,8,15,25)):
        try:
            if d is None: p,c,C,_=F.fit(None,p0=p0.copy())
            else: p,*_=F.fit(1/d,prior=True); p,c,C,_=F.fit(None,p0=p)
        except Exception: continue
        if best is None or c<best[1]: best=(p,c,C)
    return (F,)+best
def show(tag,F,p,c,C,full=False):
    n=2*len(F.t)-6; e=F.elerr(p,C); r=F.res(p); o=dict(run=tag,chi2=round(c,1),dof=n,chance=float("%.3g"%X2.sf(c,n)),elements={k:[float("%.8g"%a),float("%.2g"%b)] for k,(a,b) in e.items()},residuals=[[q[6],round(q[0]-2400000.5,3),*np.round(v,2).tolist(),q[3]] for q,v in zip(F.O,r)]); print(tag,"chi2",o["chi2"],"dof",n,"chance",o["chance"],{k:o["elements"][k] for k in("a","e","i","q","node","peri","r_helio")},flush=True)
    if full: print("   ",o["residuals"],flush=True)
    return o
def predict(F,p,C,q):
    G=mk([q]); 
    for a in("t0","r0","d0","o0","n","a","b"): setattr(G,a,getattr(F,a))
    J=[]
    for j in range(6): h=np.sqrt(C[j,j])*.05+1e-15; a=p.copy(); a[j]+=h; b=p.copy(); b[j]-=h; J.append((G.res(a)-G.res(b)).ravel()/2/h)
    J=np.array(J).T; V=J@C@J.T; m=G.res(p).ravel(); return m,np.sqrt(np.linalg.eigvalsh(V)),float(m@np.linalg.solve(V+np.diag((G.e**2).ravel()),m))
if __name__=="__main__":
    out=dict(euclid_places_in_file=nE,euclid_used=len(EU),runs=[]); F0,p0,c0,C0=solve(BASE); out["runs"].append(show("S31+ZTF",F0,p0,c0,C0,True)); out["predictions"]=[]
    for n,s in enumerate(S):
        for m,a in enumerate(s):
            r,w,x=predict(F0,p0,C0,pt(a)); out["predictions"].append(dict(image=a["image"],source=m+1,sn=a["sn"],mag=a["mag"],miss=np.round(r,1).tolist(),error_axes=np.round(w[::-1],1).tolist(),chi2_2=round(x,2))); print("S31+ZTF against",a["image"],m+1,"sn",a["sn"],"miss",np.round(r,1),"axes",np.round(w,1),"chi2 %.1f"%x,flush=True)
    r=[]
    for i,j in itertools.product([None]+list(range(len(S[0]))),[None]+list(range(len(S[1])))):
        if i is None and j is None: continue
        L_=BASE+([pt(S[0][i])] if i is not None else [])+([pt(S[1][j])] if j is not None else []); b=solve(L_,p0); d=dict(s2024=None if i is None else i+1,s2021=None if j is None else j+1,chi2=round(b[2],1),dof=2*len(L_)-6,chance=float("%.3g"%X2.sf(b[2],2*len(L_)-6)))
        be=solve(L_+EU,b[1]); d.update(chi2_euclid=round(be[2],1),dof_euclid=2*(len(L_)+len(EU))-6,chance_euclid=float("%.3g"%X2.sf(be[2],2*(len(L_)+len(EU))-6))); r.append(d); print(d,flush=True)
        if i==0 and j==0: out["runs"]+=[show("S31+ZTF+DECam",b[0],*b[1:],True),show("S31+ZTF+DECam+Euclid",be[0],*be[1:],True)]; bb=b
    out["combinations"]=r; be=solve(BASE+EU,p0); out["runs"].append(show("S31+ZTF+Euclid",be[0],*be[1:])); m,w,x=predict(bb[0],bb[1],bb[3],EU[0]); out["euclid_predicted_without_it"]=dict(miss=np.round(m,2).tolist(),axes=np.round(w,2).tolist(),chi2_2=round(x,2)); print("Euclid predicted",out["euclid_predicted_without_it"]); json.dump(out,open(sys.argv[6],"w"),indent=1)

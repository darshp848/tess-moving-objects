"""Y: orbit through ZTF places, S6 track and my CFHT place; how far off is S33 1-2? usage: y_orbit.py de440s.bsp TRACKS OBSALL MEASURED out.json"""
import sys,json,subprocess,numpy as np,orbit; from orbit import *
T_=[x for x in json.load(open(sys.argv[2])) if x["no"]=="C54"][0]["track"]; A=json.load(open(sys.argv[3])); Y=json.load(open(sys.argv[4])); o=Y["sources"][0]
def at(m,lo,la,h): orbit.LOC=EarthLocation.from_geodetic(lo*u.deg,la*u.deg,h*u.m); return orbit.observer(m)
def tess(jds):
    a=["curl","-s","-G","-m","40","https://ssd.jpl.nasa.gov/api/horizons.api","-d","format=text"]
    for k,v in dict(COMMAND="-95",EPHEM_TYPE="VECTORS",CENTER="@0",TLIST=" ".join("%.6f"%j for j in jds),OUT_UNITS="AU-D",REF_PLANE="FRAME",VEC_TABLE="1",CSV_FORMAT="YES").items(): a+=["--data-urlencode",f"{k}='{v}'"]
    t=subprocess.run(a,capture_output=True,text=True).stdout; return [np.array([float(v) for v in l.split(",")[2:5]]) for l in t.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
k=[0,4,8]; jd=[T_["btjd"][i]+2457000 for i in k]; S6=[(j,T_["ra"][i],T_["dec"][i],10.,10.,x,"S6") for j,i,x in zip(jd,k,tess(jd))]; Z=[];S33=[]
for m,r,d,e,w in A:
    if w=="ztf": j,x=at(m,-116.8650,33.3563,1712); Z.append((j,r,d,e,e,x,"ZTF"))
    elif isinstance(w,list): S33.append((m+2400000.5+69.18/86400,r,d,e,e,np.array(w),"S33"))
j,x=at(Y["mid"],-155.46888,19.82525,4204); ME=(j,o["ra"],o["dec"],max(o["err_as"][0],.06),max(o["err_as"][1],.06),x,"CFHT")
def mk(L,ref=None):
    L=sorted(L,key=lambda q:q[0]); F=object.__new__(Fit); F.O=L; F.ra=np.radians([q[1] for q in L]); F.de=np.radians([q[2] for q in L]); F.e=np.array([[q[3],q[4]] for q in L]); F.t=np.array([q[0] for q in L]); F.obs=np.array([q[5] for q in L])
    if ref is not None:
        for a in("t0","r0","d0","o0","n","a","b"): setattr(F,a,getattr(ref,a))
        return F
    i=min(range(len(L)),key=lambda n:abs(L[n][0]-2458480)); F.t0=float(F.t[i]); F.r0,F.d0=F.ra[i],F.de[i]; F.o0=F.obs[i]; c,s=np.cos,np.sin; F.n=np.array([c(F.d0)*c(F.r0),c(F.d0)*s(F.r0),s(F.d0)]); F.a=np.array([-s(F.r0),c(F.r0),0]); F.b=np.cross(F.n,F.a); return F
def solve(L):
    F=mk(L); b=None
    for d in(10,30,45,70):
        try: p,*_=F.fit(1/d,prior=True); p,c,C,_=F.fit(None,p0=p)
        except Exception: continue
        if b is None or c<b[1]: b=(p,c,C)
    return F,*b
def pred(F,p,C,q):
    G=mk([q],F); J=[]
    for j in range(6): h=np.sqrt(C[j,j])*.05+1e-15; a=p.copy(); a[j]+=h; b=p.copy(); b[j]-=h; J.append((G.res(a)-G.res(b)).ravel()/2/h)
    J=np.array(J).T; V=J@C@J.T; m=G.res(p).ravel(); return dict(miss=np.round(m,2).tolist(),error_axes=np.round(np.sqrt(np.abs(np.linalg.eigvalsh(V)))[::-1],2).tolist(),chance=float("%.3g"%X2.sf(float(m@np.linalg.solve(V+np.diag((G.e**2).ravel()),m)),2)))
out={}
for tag,L in(("ZTF+S6",Z+S6),("ZTF+S6+CFHT",Z+S6+[ME]),("all with S33 (one point, 12 arcsec)",Z+S6+[ME,S33[1]])):
    F,p,c,C=solve(L); n=2*len(L)-6; e=F.elerr(p,C); r=dict(chi2=round(c,1),dof=n,chance=float("%.3g"%X2.sf(c,n)),elements={k:[float("%.7g"%a),float("%.2g"%b)] for k,(a,b) in e.items()},residuals=[[q[6],round(q[0]-2400000.5,2),*np.round(v,2).tolist(),q[3]] for q,v in zip(F.O,F.res(p))])
    if tag=="ZTF+S6": r["predicts_CFHT"]=pred(F,p,C,ME)
    if len(L)<len(Z)+5: r["predicts_S33"]=[pred(F,p,C,q) for q in S33]
    out[tag]=r; print(tag,json.dumps(r),flush=True); json.dump(out,open(sys.argv[5],"w"),indent=1)

"""One orbit for V: TESS S47 track (3 points, 10 arcsec per axis, spacecraft place from JPL Horizons), S46 places as given (5 arcsec),
and my place from Mt Lemmon (locked). usage: v_orbit.py de440s.bsp TRACKS OBS46 MEASURED out.json"""
import sys,json,subprocess,numpy as np; import orbit; from orbit import *
M=json.load(open(sys.argv[4])); tr=[x for x in json.load(open(sys.argv[2])) if x["no"]=="C25"][0]["track"]
def tess(jds):
    a=["curl","-s","-G","-m","50","https://ssd.jpl.nasa.gov/api/horizons.api","-d","format=text"]
    for k,v in dict(COMMAND="-95",EPHEM_TYPE="VECTORS",CENTER="@0",TLIST=" ".join("%.6f"%j for j in jds),OUT_UNITS="AU-D",REF_PLANE="FRAME",VEC_TABLE="1",CSV_FORMAT="YES").items(): a+=["--data-urlencode",f"{k}='{v}'"]
    t=subprocess.run(a,capture_output=True,text=True).stdout; return [np.array([float(v) for v in l.split(",")[2:5]]) for l in t.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
k=[0,4,8]; jd=[tr["btjd"][i]+2457000 for i in k]; X=tess(jd)
LOC52=EarthLocation.from_geodetic(-110.78872*u.deg,32.44260*u.deg,2776*u.m); orbit.LOC=LOC52
O=[(j,tr["ra"][i],tr["dec"][i],10,10,x,"S47") for j,i,x in zip(jd,k,X)]
for m,r,d,e,x in json.load(open(sys.argv[3])): O.append((m+2400000.5+69.18/86400,r,d,e,e,np.array(x),"S46"))
j,x=orbit.observer(M["T_mid_mjd_utc"]); O.append((j,M["ra"],M["dec"],*M["err_as"],x,"I52")); O.sort(key=lambda q:q[0])
def mk(L):
    F=object.__new__(Fit); F.O=[]; F.ra=np.radians([q[1] for q in L]); F.de=np.radians([q[2] for q in L]); F.e=np.array([[q[3],q[4]] for q in L]); F.t=np.array([q[0] for q in L]); F.obs=np.array([q[5] for q in L]); i=[n for n,q in enumerate(L) if q[6]!="S46"][-1] if 0 else len(L)//2
    F.t0=float(F.t[i]); F.r0,F.d0=F.ra[i],F.de[i]; F.o0=F.obs[i]; c,s=np.cos,np.sin; F.n=np.array([c(F.d0)*c(F.r0),c(F.d0)*s(F.r0),s(F.d0)]); F.a=np.array([-s(F.r0),c(F.r0),0]); F.b=np.cross(F.n,F.a); return F
def solve(L):
    F=mk(L); best=None
    for d in(2.5,4,6,10,20,40):
        try: p,*_=F.fit(1/d,prior=True); p,c,C,_=F.fit(None,p0=p)
        except Exception as e: continue
        if best is None or c<best[1]: best=(p,c,C)
        print("  start",d,"chi2 %.2f dist %.3f"%(c,1/p[4]),flush=True)
    return F,*best
out={}
F,p,c,C=solve(O); n=2*len(O)-6; el=F.elerr(p,C); print("all: chi2 %.2f dof %d chance %.2f"%(c,n,X2.sf(c,n))); print({k:(round(a,3),round(b,3)) for k,(a,b) in el.items()}); r=F.res(p); print([(q[6],np.round(v,2).tolist()) for q,v in zip(O,r)])
out["all"]=dict(epoch=F.t0,chi2=round(c,2),dof=n,chance=float(X2.sf(c,n)),elements={k:[round(a,5),round(b,5)] for k,(a,b) in el.items()},residuals=[[q[6],*np.round(v,2).tolist()] for q,v in zip(O,r)])
# without my place: predict it
T=[q for q in O if q[6]!="I52"]; F2,p2,c2,C2=solve(T); G=mk(O); 
for a in("t0","r0","d0","o0","n","a","b"): setattr(G,a,getattr(F2,a))
w=np.array([i for i,q in enumerate(O) if q[6]=="I52"]); J=[]
for i in range(6): h=np.sqrt(C2[i,i])*.05; a=p2.copy(); a[i]+=h; b=p2.copy(); b[i]-=h; J.append((G.res(a,w)-G.res(b,w)).ravel()/2/h)
J=np.array(J).T; Vv=J@C2@J.T; m=G.res(p2,w).ravel(); q=float(m@np.linalg.solve(Vv+np.diag((G.e[w]**2).ravel()),m)); out["tess_only_predicts_I52"]=dict(chi2_tess=round(c2,2),miss=np.round(m,2).tolist(),pred_err=np.round(np.sqrt(np.diag(Vv)),2).tolist(),chance=float(X2.sf(q,2))); print(out["tess_only_predicts_I52"])
out["fixed_distance_chi2"]=[]
for d in(2,2.5,3,3.5,4,5): _,cc,_,_=F.fit(1/d,fixg=True); out["fixed_distance_chi2"].append((d,round(cc,1)))
print(out["fixed_distance_chi2"]); json.dump(out,open(sys.argv[5],"w"),indent=1)

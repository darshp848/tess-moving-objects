"""After the lock: (1) T without the weak image predicts it; all six together; (2) best orbit when the semimajor axis is held,
(3) absolute magnitudes. usage: extra.py de440s.bsp OUTDIR"""
import sys,json,numpy as np, orbit
from orbit import *
D=sys.argv[2]; out={}
def load(f,o,all=False): return sorted([m for m in json.load(open(f))["measurements"] if m["object"]==o and (all or m["use"])],key=lambda m:m["mid_mjd_utc"])
def best(F,p0=None,**k):
    if p0 is None: p0,*_=F.fit(1/5.,prior=True)
    return F.fit(None,p0=p0)
A=load(D+"/measured_T.json","T",True); O=[m for m in A if m["use"]]; F=Fit(O); p,c,C,_=best(F); G=Fit(A,t0=F.t0)
G.n,G.a,G.b,G.o0=F.n,F.a,F.b,F.o0; w=[k for k,m in enumerate(A) if not m["use"]]
def predict(F,p,C,G,w):
    J=[]
    for j in range(6):
        h=np.sqrt(C[j,j])*.1; a=p.copy(); a[j]+=h; b=p.copy(); b[j]-=h; J.append((G.res(a,w)-G.res(b,w)).ravel()/2/h)
    J=np.array(J).T; V=J@C@J.T; r=G.res(p,w).ravel(); V2=V+np.diag((G.e[w]**2).ravel()); ch=float(r@np.linalg.solve(V2,r)); return dict(miss=[round(float(v),2) for v in r],pred_err=[round(float(v),2) for v in np.sqrt(np.diag(V))],chi2=round(ch,2),chance=round(float(X2.sf(ch,len(r))),3),area_3sigma_as2=round(float(np.pi*9*np.sqrt(np.linalg.det(V2))),1))
out["T_predict_weak_image"]=predict(F,p,C,G,np.array(w))
q,cc,CC,_=G.fit(None,p0=p.copy()); out["T_all_six"]=dict(chi2=round(cc,2),dof=6,elements={k:[round(v,5),round(s,5)] for k,(v,s) in G.elerr(q,CC).items()},residuals=np.round(G.res(q),3).tolist())
# held semimajor axis: add a stiff term
def held(F,p,a0):
    sc=np.sqrt(np.diag(C))
    bestc=None
    for g in(1/2.,1/3.,1/4.,1/4.6,1/4.8,1/5.,1/5.5):
        try:
            s0,*_=F.fit(g,prior=True) if 0 else (p.copy(),0)
            x=s0.copy(); x[4]=g; S=np.array([1e-5,1e-5,1e-6,1e-6,1e-3,1e-5])
            def f(z):
                y=z*S
                if not .01<y[4]<2: return np.full(2*len(F.t)+1,1e5)
                E=F.state(y); sun=np.r_[P("sun",F.t0),seg["sun"].compute_and_differentiate(F.t0)[1][:3]/AU]; r=np.linalg.norm(E[:3]-sun[:3]); v2=((E[3:]-sun[3:])**2).sum()
                return np.r_[(F.res(y)/F.e).ravel(),(2/r-v2/GM["sun"]-1/a0)*a0/1e-3]
            z=least_squares(f,x/S,x_scale="jac",max_nfev=200); c=2*z.cost
            if bestc is None or c<bestc[0]: e=F.elements(z.x*S); bestc=(round(float(c),2),round(e["e"],3),round(e["i"],2),round(e["dist"],3))
        except Exception as ex: pass
    return bestc
for nm,FF,pp in(("T_five",F,p),("T_six",G,q)): out[nm+"_held_a"]={a:held(FF,pp,a) for a in(2.7,3.2,4.0,5.2,7,10,13,20,40)}
json.dump(out,open(D+"/extra.json","w"),indent=1); print(json.dumps(out,indent=0)[:3500])
for o,f in(("P","measured.json"),("Q","measured.json"),("T","measured_T.json")):
    M=load(D+"/"+f,o); F=Fit(M); p,c,C,_=F.fit(1/20.,prior=True); p,c,C,_=F.fit(None,p0=p); so=prop(F.state(p),F.t0,F.t)
    for m,t,ob in zip(M,F.t,F.obs):
        x=so(t)[:3]; s=P("sun",t); r=np.linalg.norm(x-s); d=np.linalg.norm(x-ob); al=np.degrees(np.arccos((x-s)@(x-ob)/r/d)); pr=m["mag"]+dict(g=-.55,r=0,i=.2,z=.3)[m["band"]]-5*np.log10(r*d)
        print(o,m["name"],m["band"],"r %.2f d %.2f phase %.1f"%(r,d,al),"mag",m["mag"],"+-",m["mag_err"],"H_r at zero-slope %.2f"%pr, "with 0.05/deg %.2f"%(pr-.05*al))

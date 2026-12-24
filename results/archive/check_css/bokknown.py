"""Known-answer tests on the Bok night 2025-03-23: implants before subtraction, and a known asteroid at its SkyBoT place (station V00)."""
from bok import *
N,rows=lists("peak3"); n="2025-03-23"; row=rows[n]; ims=N[n]; refs={k:N[k] for k in ("2025-03-21","2026-05-31")}; res={}
def grp(ra0,dec0):
    gs=gaia(ra0,dec0); return [load(i,ra0,dec0,gs) for i in ims],{k:[o for o in (load(i,ra0,dec0,gs) for i in v) if o is not None] for k,v in refs.items()}
ra0,dec0=float(row["ra_deg"]),float(row["dec_deg"]); G=float(row["G_expected"]); T,L=grp(ra0,dec0); star=T[0].star; rng=np.random.default_rng(1)
a=np.arange(-230,231,30.); X,Y=np.meshgrid(a,a); X=X.ravel()+rng.uniform(-8,8,X.size); Y=Y.ravel()+rng.uniform(-8,8,Y.size); k=starok(X,Y,star)&(np.hypot(X,Y)>25); X,Y=X[k],Y[k]; pl=[tan(o.im["ra"],o.im["dec"],ra0,dec0) for o in T]
for o,(x,y) in zip(T,pl):
    px,py=o.topix(X+x,Y+y); f=10**(.4*(o.zp-G)); ny,nx=o.shape
    for u,v in zip(px,py):
        x0,y0=int(round(u)),int(round(v))
        if 9<x0<nx-10 and 9<y0<ny-10: yy,xx=np.mgrid[y0-8:y0+9,x0-8:x0+9]; o.d[y0-8:y0+9,x0-8:x0+9]+=rng.poisson(f*moffat(xx-u,yy-v,o.psf)*o.gain)/o.gain
R,Rs=chk.reference([o for v in L.values() for o in v]); [chk.subtract(o,R,Rs) for o in T]
f,s,_,_=measure(T,pl,np.stack([X,Y],-1)); fe=10**(.4*(25-G)); q=np.isfinite(f); res["implants"]=dict(n=int(q.sum()),G=G,ratio=float(f[q].mean()/fe),ratio_err=float(f[q].std()/fe/np.sqrt(q.sum())),scatter=float(f[q].std()/fe)); print(res,flush=True)
def sk(jd,ob="V00"):
    c=f"{WK}dl/bok_sky_{jd:.6f}.txt"; r=open(c).read() if os.path.exists(c) else ""
    for t in range(6):
        if r: break
        try:
            r=S.get("https://ssp.imcce.fr/webservices/skybot/api/conesearch.php",params={"-ep":f"{jd:.6f}","-ra":f"{ra0:.5f}","-dec":f"{dec0:.5f}","-rd":.3,"-mime":"text","-output":"basic","-observer":ob,"-from":"python"},timeout=20).text
            if "Flag: 1" not in r: r=""; time.sleep(3)
            else: open(c,"w").write(r)
        except Exception: r=""; time.sleep(3)
    out={}
    for l in r.split("\n"):
        w=[x.strip() for x in l.split("|")]
        if l.startswith("#") or len(w)<9: continue
        h=[float(x) for x in w[2].split()]; d=[float(x) for x in w[3].split()]; out[w[1]]=(15*(h[0]+h[1]/60+h[2]/3600),d[0]+d[1]/60+d[2]/3600,float(w[5]))
    return out
json.dump(res,open(OUT+"round2_tests.json","w"),indent=1)
Q=[sk(i["jd_mid"]) for i in ims]
for nm in ("2021 JJ71",):
    if not all(nm in q for q in Q): print(nm,"no place"); continue
    c=Q[1][nm]
    try: T,L=grp(c[0],c[1])
    except Exception as e: print(nm,repr(e)[:80]); continue
    if any(o is None for o in T) or not sum(map(len,L.values())): print(nm,"no images"); continue
    pl=[tan(q[nm][0],q[nm][1],c[0],c[1]) for q in Q]; R,Rs=chk.reference([o for v in L.values() for o in v]); [chk.subtract(o,R,Rs) for o in T]
    b=[best(o,*p) for o,p in zip(T,pl)]; f,s,_,_=measure(T,pl,np.zeros((1,2)))
    res[nm]=dict(V=c[2],sn_exact_formal=float(f[0]/s[0]),G=float(25-2.5*np.log10(f[0])) if f[0]>0 else None,offsets=[[round(v[0],2),round(v[1],2),round(v[2]/v[3],1)] for v in b]); print(nm,res[nm],flush=True)
json.dump(res,open(OUT+"round2_tests.json","w"),indent=1)

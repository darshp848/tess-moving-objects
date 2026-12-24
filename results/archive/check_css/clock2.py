"""Are the December time labels right? Numbered asteroids at their JPL Horizons places for the header time (= jd_mid) of each image,
and for the time one day later or earlier (the calendar date printed in the 'utc' text of the image list)."""
from night import *
def hor(num,jds):
    p=f"{WK}dl/hor_{num}_{jds[0]:.5f}.txt"
    if not os.path.exists(p):
        q={"format":"text","COMMAND":f"'{num};'","OBJ_DATA":"'NO'","EPHEM_TYPE":"'OBSERVER'","CENTER":"'G96@399'","TLIST":"'"+" ".join(f"{j:.6f}" for j in jds)+"'","TLIST_TYPE":"'JD'","TIME_TYPE":"'UT'","QUANTITIES":"'1,9'","ANG_FORMAT":"'DEG'","EXTRA_PREC":"'YES'","CSV_FORMAT":"'YES'"}
        for t in range(3):
            try:
                r=S.get("https://ssd.jpl.nasa.gov/api/horizons.api",params=q,timeout=40)
                if "$$SOE" in r.text: open(p,"w").write(r.text); break
                print(r.status_code,r.text[:300])
            except requests.RequestException as e: print(repr(e)[:100])
            time.sleep(3)
        else: return None
    t=open(p).read().split("$$SOE")[1].split("$$EOE")[0].strip().split("\n"); return [(float(l.split(",")[3]),float(l.split(",")[4]),float(l.split(",")[5])) for l in t]
def num(s): # unpack MPC packed number
    a="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"; return a.index(s[0])*10000+int(s[1:])
if __name__=="__main__":
    p0=OUT+"clock.json"; Z=json.load(open(p0)) if os.path.exists(p0) else {}
    for a in sys.argv[1:]:
        o,n,*nm=a.split(":"); N=nights(o); ims=N[n]["ims"]; fld=N[n]["row"]["field"]; j0=[i["jd_mid"] for i in ims]; du=round(Time(ims[0]["utc"],scale="utc").jd-j0[0])
        refs=sorted([m for m in N if m!=n and N[m]["row"]["field"]==fld and N[m]["ims"]],key=lambda m:abs(N[m]["ims"][0]["jd_mid"]-j0[0]))[:2]
        for s in nm:
            for tag,off in (("header time",0),("text date",du)):
                if tag=="text date" and du==0: continue
                e=hor(num(s),[j+off for j in j0])
                if not e: continue
                ra0,dec0=e[1][0],e[1][1]; gs=gaia(ra0,dec0); T=[];O={};pl=[]
                for m in [n]+refs:
                    for q,i in enumerate(N[m]["ims"][:4]):
                        x=load(i,ra0,dec0,gs)
                        if x is None: continue
                        if m==n: T.append(x); pl.append(tan(e[q][0],e[q][1],ra0,dec0))
                        else: O.setdefault(m,[]).append(x)
                if not T or not O: print(a,s,tag,"no images",len(T)); continue
                R,Rs=reference([x for v in O.values() for x in v]); [subtract(x,R,Rs) for x in T]
                f,sg,F,E=measure(T,pl,np.zeros((1,2))); f1,s1,_,_=measure(T,pl,circ(1.0)); G=25-2.5*np.log10(f[0]) if f[0]>0 else None
                Z[f"{o}_{n}_{s}_{tag}"]=dict(asteroid=num(s),V=e[1][2],sn_exact=float(f[0]/sg[0]),sn_circle=float(np.nanmax(f1/s1)),G=G,days_added=off); print(o,n,num(s),tag,Z[f"{o}_{n}_{s}_{tag}"],flush=True); json.dump(Z,open(p0,"w"),indent=1)

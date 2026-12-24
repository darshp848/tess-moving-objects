"""Known-answer test: numbered objects near the field at their SkyBoT places, through the same code."""
from night import *
def sky(jd,ra,dec,rd):
    p=f"{WK}dl/skybot_{jd:.5f}_{ra:.3f}_{dec:.3f}_{rd}.txt"
    if not os.path.exists(p):
        for t in range(4):
            try:
                r=S.get("https://ssp.imcce.fr/webservices/skybot/api/conesearch.php",params={"-ep":f"{jd:.6f}","-ra":f"{ra:.5f}","-dec":f"{dec:.5f}","-rd":rd,"-mime":"text","-output":"basic","-loc":"G96","-from":"python"},timeout=90)
                if "Flag: -1" not in r.text: break
                time.sleep(4)
            except requests.RequestException: time.sleep(5*(t+1))
        else: raise RuntimeError("SkyBoT does not answer")
        open(p,"w").write(r.text)
    out={}
    for l in open(p):
        w=[x.strip() for x in l.split("|")]
        if l.startswith("#") or len(w)<9: continue
        h=[float(x) for x in w[2].split()]; d=w[3].split(); sg=-1 if d[0].startswith("-") else 1
        out[w[1]]=dict(num=w[0],ra=15*(h[0]+h[1]/60+h[2]/3600),dec=sg*(abs(float(d[0]))+float(d[1])/60+float(d[2])/3600),V=float(w[5]),err=float(w[6]),d=float(w[7]),cl=w[4],rate=[float(w[8]),float(w[9])])
    return out
if __name__=="__main__":
    obj,night,vmin,vmax,nmax,rd=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
    want=sys.argv[7:]; N=nights(obj); r=N[night]["row"]; ims=N[night]["ims"]; ra,dec=float(r["ra_deg"]),float(r["dec_deg"])
    q=[sky(i["jd_mid"],ra,dec,rd) for i in ims]
    L=[k for k in q[0] if (k in want) or (not want and q[0][k]["num"]!="-" and vmin<=q[0][k]["V"]<=vmax and q[0][k]["err"]<1)]
    L=[k for k in L if all(k in x for x in q)][:nmax]
    for k in L:
        try:
            c=q[len(q)//2][k]; ra0,dec0=c["ra"],c["dec"]; fld=r["field"]
            refs=sorted([m for m in N if m!=night and N[m]["row"]["field"]==fld and N[m]["ims"]],key=lambda m:abs(N[m]["ims"][0]["jd_mid"]-ims[0]["jd_mid"]))[:5]
            jobs=[(i,m) for m in [night]+refs for i in N[m]["ims"]]
            with ThreadPoolExecutor(2) as ex: list(ex.map(lambda a:cut(a[0],ra0,dec0),jobs))
            gs=gaia(ra0,dec0); T=[];O={};pl=[]
            for i,m in jobs:
                o=load(i,ra0,dec0,gs)
                if o is None: continue
                if m==night: T.append(o); u=q[ims.index(i)][k]; pl.append(tan(u["ra"],u["dec"],ra0,dec0))
                else: O.setdefault(m,[]).append(o)
            if len(T)<3 or not O: print(k,"no images",len(T)); continue
            nm=(c["num"]+"_"+k.replace(" ","")) ; x=analyse(nm,night,T,pl,O,c["V"]-0.2,1.0); x["V"]=c["V"]; x["class"]=c["cl"]; x["rate"]=c["rate"]; save(x,"known.json"); print("V%.1f"%c["V"],c["cl"],c["rate"],short(x),flush=True)
        except Exception as e: print(k,"ERROR",repr(e)[:200],flush=True)

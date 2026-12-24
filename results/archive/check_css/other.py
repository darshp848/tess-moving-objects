"""Bok: the same sky place in the other nights of the field, measured in the images themselves (no subtraction), against shifted places."""
from bok import *
def go(obj,night):
    N,rows=lists(obj); row=rows[min(rows,key=lambda k:abs(Time(k).jd-Time(night).jd))]; ra0,dec0=float(row["ra_deg"]),float(row["dec_deg"]); gs=gaia(ra0,dec0); out={}
    fe=10**(.4*(25-float(row["G_expected"]))); t0=[i for i in N[night] if i["edge_arcsec"]>60]
    for k in N:
        v=[i for i in N[k] if row["field"] in i["product"] and i["edge_arcsec"]>60]
        if not v: continue
        L=[o for o in (load(i,ra0,dec0,gs) for i in v) if o is not None]
        if not L: continue
        [nosub(o) for o in L]; pl=[tan(i["ra"],i["dec"],ra0,dec0) for i in t0][:len(L)]
        sh=shifts(); sh=sh[starok(sh[:,0],sh[:,1],L[0].star)]; f0,s0,_,_=measure(L[:len(pl)],pl,sh); f,s,_,_=measure(L[:len(pl)],pl,np.zeros((1,2))); c=rob(f0/s0); m=np.nanmedian(f0/s0)
        out[k]=dict(sn=round(float((f[0]/s[0]-m)/c),2),ratio=round(float((f[0]-m*s[0])/fe),2),err=round(float(s[0]*c/fe),2),own_night=k==night)
    d=np.hypot(L[0].star[0],L[0].star[1]); j=np.argsort(d)[:2]; print(obj,night,out,"nearest Gaia",[(round(float(d[i]),1),round(float(L[0].star[2][i]),1)) for i in j],flush=True); return out
if __name__=="__main__":
    Z={a:go(*a.split(":")) for a in sys.argv[1:]}; json.dump(Z,open(OUT+"round2_other_nights.json","w"),indent=1)

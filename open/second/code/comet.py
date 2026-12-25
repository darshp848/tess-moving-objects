"""Summed light in circles for a source that may be wider than a star. Fixed neighbours: their star shapes are fitted and taken away.
usage: comet.py WORK name -> adds "circles" to WORK/out/name.json"""
import sys,json,numpy as np
from phot import *; from targets import T; from chips import TARGET,EMPTY
W,name=sys.argv[1:3]; ra0,de0=[t[4:6] for t in T if t[1]==name][0]; rng=np.random.default_rng(5); g=rd(f"{W}/cat/{name}_gaia.csv"); ps=rd(f"{W}/cat/{name}_ps1.csv"); f=f"{W}/out/{name}.json"; o=json.load(open(f))
AP=(1.5,3.,5.); yy,xx=np.mgrid[-60:61,-60:61]
def circ(im,bad,x,y):
    i,j=int(round(x)),int(round(y)); 
    if min(i,j)<60 or j+61>im.shape[0] or i+61>im.shape[1]: return None
    a,b=im[j-60:j+61,i-60:i+61],bad[j-60:j+61,i-60:i+61]; r=np.hypot(xx+i-x,yy+j-y)*.263; s=(r>8)&(r<14)&~b; bg=np.median(a[s]) if s.sum()>100 else 0
    return [float((a[r<=A]-bg).sum()) if not b[r<=A].any() else np.nan for A in AP]
def one(e,c,ra,de,target):
    k=Chip(W,e,c,g,ps,ra0,de0,rng); x,y=k.pix(ra,de); im=k.im.copy(); d=np.hypot(k.src["x"]-x,k.src["y"]-y)*.263; nb=[]
    for q in np.where((d<16)&(d>(1.5 if target else 0)))[0]:
        if not target and d[q]<=1.5: continue
        z=k.fit(k.src["x"][q],k.src["y"][q],im=im)
        if z is None or z["f"]<=0: continue
        i,j=int(round(z["x"])),int(round(z["y"]))
        if min(i,j)<R or j+R+1>k.ny or i+R+1>k.nx: continue
        im[j-R:j+R+1,i-R:i+R+1]-=(z["f"]*k.model(z["x"],z["y"],i,j,R)).astype("f4"); nb.append([round(float(d[q]),2),round(float(k.zp-2.5*np.log10(z["f"])),2)])
    v=circ(im,k.bad,x,y); B=[circ(k.im,k.bad,a,b) for a,b in k.blanks(x,y,200)]; B=np.array([b for b in B if b]); sg=[rob(b[np.isfinite(b)]) for b in B.T]
    st=[]
    for a,b,fl in zip(k.sx,k.sy,k.sf):
        dd=np.hypot(k.src["x"]-a,k.src["y"]-b)*.263
        if ((dd>1.5)&(dd<9)).any() or fl*.7<60*sg[2]: continue
        u=circ(k.im,k.bad,a,b)
        if u and np.isfinite(u).all(): st.append(np.array(u)/fl)
    fr=np.median(st,0) if len(st)>2 else [np.nan]*3
    r=dict(exp=e,ccd=c,band=k.band,mjd=round(k.mid,4),neighbours_removed=nb,sum=v and [round(q,1) for q in v],sn=v and [round(q/s,1) for q,s in zip(v,sg)],mag=v and [round(float(k.zp-2.5*np.log10(q)),2) if q>0 else None for q in v],mag_err=v and [round(float(1.0857*s/abs(q)),2) for q,s in zip(v,sg)],limit3=[round(float(k.zp-2.5*np.log10(3*s)),2) for s in sg],stars=len(st),star_circle_over_psf=[round(float(q),3) for q in fr],zp=k.zp)
    return r,v,sg
ra,de=o.get("ra",ra0),o.get("dec",de0); r,v,sg=one(*TARGET[name],ra,de,True); fl=[p for p in o["peaks"] if p["off"]<=3]
if "ra" in o: 
    F=10**(-.4*(o["mag"]-r["zp"])); r["source_circle_over_psf"]=[round(q/F,3) for q in v]; r["error_of_that"]=[round(s/F,3) for s in sg]
o["circles_arcsec"]=AP; o["circles"]=r; o["circles_other_nights"]=[]
for e,c in EMPTY[name]:
    try: q=one(e,c,ra,de,False)[0]
    except Exception as ex: print("     unusable",e,c,ex); continue
    o["circles_other_nights"].append(q)
json.dump(o,open(f,"w"),indent=1); print(name,json.dumps(r)); [print("    ",q["exp"],q["band"],q["sn"],q["limit3"],q["neighbours_removed"]) for q in o["circles_other_nights"]]

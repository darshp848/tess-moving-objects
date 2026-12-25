"""Y: check in Pan-STARRS pictures, short list, lock. usage: y_lock.py DIR out.json"""
import sys,json,os,datetime,pickle,numpy as np,warnings; from astropy.io import fits; from astropy.wcs import WCS; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
warnings.filterwarnings("ignore"); D=sys.argv[1]; y=json.load(open(D+"/y.json")); PS={}
for b in "griz":
    try: PS[b]=fits.open(f"{D}/p_{b}.fits")[0]
    except Exception: pass
def ap(b,ra,de):
    im=PS[b].data.astype(float); X,Y=[int(round(float(t))) for t in WCS(PS[b].header).all_world2pix(ra,de,0)]
    if not(12<X<im.shape[1]-13 and 12<Y<im.shape[0]-13): return None
    bx=np.array([[np.nanmean(im[v-2:v+3,u-2:u+3]) for u in range(5,im.shape[1]-5,9)] for v in range(5,im.shape[0]-5,9)]).ravel(); m=np.nanmedian(bx); lo=bx[bx<m]; s=1.4826*np.nanmedian(m-lo); return round(float((np.nanmean(im[Y-2:Y+3,X-2:X+3])-m)/s),1)
S=[]
for o in [q for q in y["sources"] if np.isfinite(q["ra"])]:
    k=[v for v in o["sn"] if v]; o["ps1_box_sn"]={b:ap(b,o["ra"],o["dec"]) for b in PS}; o["in_all_six"]=len(k)==6 and min(k)>=3; near=min(p[0] for p in o["nearest_ps1"]); br=min([p[0] for p in o["nearest_ps1"] if (p[1] or 99)<17.5]+[99])
    o["clean"]=bool(o["in_all_six"] and .7<=o["width"]<=1.4 and near>2 and br>6 and max(np.hypot(*o["err_as"]),0)<.12); S.append(o)
S.sort(key=lambda o:(not o["clean"],o["r"])); y.update(sources=S,object="Y",status="Second program, measured blind from a rounded place. No astronomer has checked it.",locked_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),note="All Pan-STARRS sources were fitted together with the trailed star shape and taken away. clean: in all six images, width 0.7 to 1.4 of the stars, no catalogued source within 2 arcsec, none brighter than r 17.5 within 6. ps1_box_sn: light in Pan-STARRS pictures at the place (1.25 arcsec box) over the scatter of the lower half of all boxes.")
json.dump(y,open(sys.argv[2],"w"),indent=1,default=float)
for o in S[:14]: print(o["clean"],o["ra"],o["dec"],o["err_as"],"r",o["r"],"sum",o["sn_sum"],o["sn"],"w",o["width"],"near",[p[:2] for p in o["nearest_ps1"][:2]],"PS1",o["ps1_box_sn"])
C=[o for o in S if o["clean"] and o["r"]<22.9]; R=pickle.load(open(D+"/res.pkl","rb")); f,ax=plt.subplots(len(C),4,figsize=(7,1.8*len(C)),squeeze=False); json_s=S
for a,o in zip(ax,C):
    s=next(q for q in o["each"] if q["image"]==2246750); num,res,im,(x0,y0,x1,y1)=next(q for q in R if q[0]==2246750); pos=None
    for A in a: A.axis("off")
    for A,b in zip(a[2:],"ri"):
        if b in PS: X,Y=[int(round(float(t))) for t in WCS(PS[b].header).all_world2pix(o["ra"],o["dec"],0)]; c=PS[b].data[max(Y-35,0):Y+36,max(X-35,0):X+36]; m=np.median(c); q=1.48*np.median(abs(c-m)); A.imshow(c,origin="lower",cmap="gray",vmin=m-2*q,vmax=m+8*q); A.set_title("PS1 "+b,fontsize=7)
    h=[x for x in fits.open(f"{sys.argv[3]}/2246750.fits") if x.data is not None and x.data.ndim==2][0]; X,Y=[float(t) for t in WCS(h.header).all_world2pix(o["ra"],o["dec"],0)]; X,Y=int(X),int(Y)
    for A,d,t in((a[0],im,"CFHT 2246750"),(a[1],res,"stars taken away")): c=d[max(Y-y0-45,0):Y-y0+46,max(X-x0-45,0):X-x0+46]; q=1.48*np.median(abs(c-np.median(c))); A.imshow(c,origin="lower",cmap="gray",vmin=-2*q,vmax=9*q); A.set_title(f"{t} r {o['r']}",fontsize=7)
plt.savefig(sys.argv[4],dpi=75,bbox_inches="tight")

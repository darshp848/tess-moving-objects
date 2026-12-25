import sys,json,numpy as np; from astropy.io import fits; from astropy.wcs import WCS; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
D=sys.argv[1]; L={a["id"]:a for a in json.load(open(D+"/list2.json"))}; ids=[1,10,25,47,99,151,173]; ids=[int(v) for v in sys.argv[3].split(",")]; f,ax=plt.subplots(2,len(ids),figsize=(1.7*len(ids),3.7)); FL={2184196:"a",2184197:"a",2184198:"a",2506865:"b",2770934:"c",2780503:"d",2780758:"d"}
for k,i in enumerate(ids):
    a=L[i]; h=fits.open(f"{D}/{a['image']}.fits")[a["ccd"]]; w=WCS(h.header)
    x,y=[float(v) for v in w.all_world2pix(a["ra"],a["dec"],0)]; X,Y=int(x),int(y); c=h.data[max(Y-50,0):Y+51,max(X-50,0):X+51].astype(float); m=np.median(c); s=1.48*np.median(abs(c-m)); ax[0,k].imshow(c,cmap="gray",vmin=m-2*s,vmax=m+10*s,origin="lower"); ax[0,k].set_title(f"{a['image']} r {a['mag']}",fontsize=7)
    p=fits.open(f"{D}/{FL[a['image']]}_r.fits")[0]; x,y=[int(round(float(v))) for v in WCS(p.header).all_world2pix(a["ra"],a["dec"],0)]; c=p.data[max(y-38,0):y+39,max(x-38,0):x+39]; m=np.median(c); s=1.48*np.median(abs(c-m)); ax[1,k].imshow(c,cmap="gray",vmin=m-2*s,vmax=m+10*s,origin="lower"); ax[1,k].set_title("Pan-STARRS r",fontsize=7); [ax[r,k].axis("off") for r in(0,1)]
plt.savefig(sys.argv[2],dpi=80,bbox_inches="tight")

"""Picture of V: difference images summed along its motion, along the stars and along the reversed motion (90 arcsec wide, north up, west right)."""
import sys,json,numpy as np; from v_measure import *; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
m=json.load(open(sys.argv[-2])); p=m["xy"]; L=Loc(int(round(p[0])),int(round(p[1]))); f,ax=plt.subplots(1,4,figsize=(11,3))
Y,Xx=np.mgrid[-R:R+1,-R:R+1]
def co_(vw,vn,sel): return np.mean([map_coordinates(L.D[i]*L.m,[Y+R+vn*hr[i],Xx+R+vw*hr[i]],order=1) for i in np.arange(48)[sel]],0)
for a,(t_,q) in zip(ax,(("along its motion, 48 images",(p[2],p[3],slice(None))),("first half",(p[2],p[3],slice(0,24))),("second half",(p[2],p[3],slice(24,48))),("along the reversed motion",(-p[2],-p[3],slice(None))))):
    a.imshow(co_(*q),origin="lower",cmap="gray",vmin=-6,vmax=14,extent=[-R,R,-R,R]); a.set_title(t_,fontsize=8); a.plot(0,0,"o",ms=20,mfc="none",mec="r",lw=.6); a.axis("off")
plt.savefig(sys.argv[-1],dpi=80,bbox_inches="tight")

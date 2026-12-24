"""Is the source spread out? Stack of cutouts on the measured places (30 arcsec boxes), each on the seeing of its night; same with stars of S/N 20 to 200 of the same chips. One chip at a time."""
import json,sys; from orb import *; import dec,det,dlook; from scipy.ndimage import map_coordinates
R=json.load(open(D+'out/cenF.json')); k0=int(sys.argv[1]); r=R[k0]; c=r['chip']; k=dlook.cat(c); z=dlook.zpc(c,float(r['ra']),float(r['dec']),r['band']); a,w,h=dec.load(c); a=np.where(k['bad'],np.nan,a); u=np.arange(-20,20.01,.25)
X,Y=np.meshgrid(u,u)
def cut(ra,de): x,y=w.all_world2pix(ra,de,0); q=map_coordinates(a,[float(y)+Y/.262,float(x)+X/.262],order=1,cval=np.nan); rr=np.hypot(X,Y); return q-np.nanmedian(q[(rr>13)&(rr<20)])
S=[p for p in k['P'] if 60<p['sn']<400 and .8<p['m2']/z['m2']<1.2][:60]; q=[]
for p in S:
    t=cut(p['ra'],p['dec']); pk=np.nansum(t[np.hypot(X,Y)<1.5]); q.append(t/pk)
q=np.nanmedian(q,0); t=cut(float(r['ra']),float(r['dec'])); f=.4*(z['zp']); rr=np.hypot(X,Y); m=[round(float(z['zp']-2.5*np.log10(max(np.nansum(np.where(rr<R_,t,0))*(.25/.262)**2,1e-9))),2) for R_ in (1.5,3,5,8)]
np.savez(D+f"out/prof_{r['image']}.npz",t=t*10**(-.4*(z['zp']-30)),star=q,ap=m); print(r['image'],r['band'],'aperture mags radius 1.5 3 5 8 arcsec:',m)

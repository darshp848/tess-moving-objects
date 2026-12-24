"""Centroid, S/N, magnitude of the compact source near (dE,dN) of a prediction; zero point and astrometric shift from the DR10 coadd stars."""
import json,sys; from orb import *; import dec,det; from dlook import cat,zpc; from scipy.ndimage import gaussian_filter
def one(im,b,c,ra0,de0,rad=2.5,CATclear=True):
    import dlook; dlook.CAT.clear(); k=cat(c); z=zpc(c,ra0,de0,b); a,w,h=dec.load(c); fw=k['fw']; sg=fw/2.355; x0,y0=[float(v) for v in w.all_world2pix(ra0,de0,0)]; H,W=a.shape; r=int(rad/.262)+1; X0,Y0=int(round(x0)),int(round(y0))
    if not(40<X0<W-40 and 40<Y0<H-40): return dict(image=im,band=b,chip=c,edge=True)
    sn=k['sn'][Y0-r:Y0+r+1,X0-r:X0+r+1].astype(float); yy,xx=np.mgrid[-r:r+1,-r:r+1]; sn=np.where(np.hypot(xx+X0-x0,yy+Y0-y0)<rad/.262,sn,-99); j,i=np.unravel_index(sn.argmax(),sn.shape); X,Y=X0+i-r,Y0+j-r; S=float(sn[j,i])
    q=k['sn'][Y-1:Y+2,X-1:X+2].astype(float); f=lambda m,o,p:0 if m+p-2*o==0 else .5*(m-p)/(m+p-2*o)*1.; dx=float(np.clip(f(q[1,0],q[1,1],q[1,2]),-1,1)); dy=float(np.clip(f(q[0,1],q[1,1],q[2,1]),-1,1)); ra,de=[float(v) for v in w.all_pix2world(X+dx,Y+dy,0)]; bad=int(k['bad'][Y-4:Y+5,X-4:X+5].sum())
    o=dict(image=im,band=b,chip=c,sn=round(S,1),fwhm=round(fw*.262,2),bad=bad)
    if z: ra-=z['dE']/3600/np.cos(np.radians(de0)); de-=z['dN']/3600; o['mag']=round(z['depth5']-2.5*np.log10(max(S,.1)/5),2); o['zsd']=round(z['sd'],3)
    e,n=det.off(ra,de,ra0,de0); o.update(ra=round(ra,6),dec=round(de,6),E=round(float(e),2),N=round(float(n),2),err=round(fw*.262/2.355/max(S,1)*1.2+.05,2)); return o
if __name__=='__main__':
    q0={x['image']:x for x in json.load(open(D+'out/pred_cloud2.json'))}; J=[(q['image'],q['band'],q['chips'][0],q['ra'],q['dec']) for q in json.load(open(D+'out/predF.json')) if q['chips'] and q['image']!='c4d_190628_070202']
    X=np.load(D+'out/cloudF.npz')['X']
    for im,c in (('c4d_170912_015544','decam-676755-N9'),('c4d_170923_005413','decam-680433-S18')): a,d=sky(X[:1],[q0[im]['mjd']],'decam'); J.append((im,q0[im]['band'],c,float(a[0,0]),float(d[0,0])))
    R=[]
    for im,b,c,ra,de in sorted(J):
        try: o=one(im,b,c,ra-(-1.7)/3600/np.cos(np.radians(de)),de-4.4/3600)
        except Exception as e: print(im,c,type(e).__name__); continue
        o['mjd']=q0[im]['mjd']; R.append(o); print(o)
    json.dump(R,open(D+'out/cenF.json','w'),indent=0)

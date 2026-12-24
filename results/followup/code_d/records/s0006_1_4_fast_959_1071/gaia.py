# tie the two DECam places to Gaia DR3 (proper motion to 2019.03)
import sys; sys.argv=['x']; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_d')
from decdiff import *
from decpair import shape
import requests,csv,io,json
r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY="SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',85.995,11.604,0.06)) AND phot_g_mean_mag BETWEEN 17 AND 20.7 AND pmra IS NOT NULL"),timeout=100); G=np.array([[float(v) for v in x.values()] for x in csv.DictReader(io.StringIO(r.text))]); print('Gaia stars',len(G))
cc=np.cos(np.radians(11.6)); gr=G[:,0]+G[:,2]*3.03/3.6e6/cc; gd=G[:,1]+G[:,3]*3.03/3.6e6
def cen(a,x,y,R=7):
    from scipy.optimize import curve_fit
    X,Y=int(round(x)),int(round(y)); s=a[Y-R:Y+R+1,X-R:X+R+1]; yy,xx=np.mgrid[-R:R+1,-R:R+1]; ok=np.isfinite(s)
    g=lambda q,A,x0,y0,s1,s2,t,b: (A*np.exp(-((q[0]-x0)*np.cos(t)+(q[1]-y0)*np.sin(t))**2/2/s1**2-(-(q[0]-x0)*np.sin(t)+(q[1]-y0)*np.cos(t))**2/2/s2**2)+b)
    p,c=curve_fit(g,(xx[ok],yy[ok]),s[ok],p0=[np.nanmax(s),0,0,2.2,2.2,0,0],maxfev=4000); return X+p[1],Y+p[2],np.sqrt(np.diag(c))[1:3]*.263,p[0]
out=[]
for q,(ra,de) in enumerate(((86.019691,11.598425),(85.970527,11.609588))):
    d,bad,w,zp,t=load(q); a=np.where(bad,np.nan,flat(d,bad)); D=[]
    for r_,d_ in zip(gr,gd):
        x,y=w.all_world2pix(r_,d_,0)
        if not(12<x<2034 and 12<y<4080) or bad[int(y)-6:int(y)+7,int(x)-6:int(x)+7].any(): continue
        try: X,Y,e,A=cen(a,float(x),float(y))
        except Exception: continue
        r2,d2=w.all_pix2world(X,Y,0); v=((r2-r_)*cc*3600,(d2-d_)*3600,np.hypot((r_-ra)*cc,d_-de)*3600)
        if np.hypot(*v[:2])<.6: D.append(v)
    D=np.array(D); near=D[D[:,2]<130]; m=np.median(near[:,:2],0); s=1.48*np.median(abs(near[:,:2]-m),0); x,y=w.all_world2pix(ra,de,0); X,Y,e,A=cen(a,float(x),float(y)); r2,d2=map(float,w.all_pix2world(X,Y,0)); print('night',q+1,'stars',len(D),len(near),'image minus Gaia (")',m.round(3),'scatter',s.round(3),'source centroid error',e.round(3),'place before',round(r2,6),round(d2,6)); r2-=m[0]/3600/cc; d2-=m[1]/3600; print('   tied to Gaia',round(r2,7),round(d2,7),'mid time',t); out.append([t,'decam',r2,d2,round(float(np.hypot(.04,max(e))),3)])
json.dump(out,open('ground.json','w')); print(out)

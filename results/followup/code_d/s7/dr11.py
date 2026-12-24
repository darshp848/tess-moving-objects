"""Rule 8 on the viewer images of 30 January 2024 (layer ls-dr11). Sky ring subtracted locally."""
import sys; sys.argv=['x']; sys.path[:0]=['/home/user/tess-moving-objects/results/followup/code_d/s7']
from check import *; from scipy.ndimage import median_filter,uniform_filter; from pathlib import Path
LAY='ls-dr11'; f.legacy_at.__defaults__=(LAY,); o,s=pickle.load(open(D+'fit5.pkl','rb')); C=cloud(s[:2000],1800,1850); T=lambda a,e: Time(a).mjd+e/2/86400
EX=[('c4d_240130_024411',T('2024-01-30T02:44:11',94)),('c4d_240130_024615',T('2024-01-30T02:46:15',95))]; half=260; n=np.arange(-50,50.1,.25); GE,GN=np.meshgrid(n,n)
from scipy.ndimage import map_coordinates
def snm(name,ra,de):
    a,w=f.ccd_image(name,LAY,D+'ccd'); x,y=[int(round(float(v))) for v in w.all_world2pix(ra,de,0)]; x0,y0=max(0,x-half),max(0,y-half); d=np.array(a[y0:y+half+1,x0:x+half+1],float)
    if min(d.shape)<100: return None
    bad=~np.isfinite(d)|(d==0); d=np.where(bad,np.median(d[~bad]),d); sk=median_filter(d[::4,::4],15); from scipy.ndimage import zoom; sk=zoom(sk,4,order=1); sk=np.pad(sk,((0,max(0,d.shape[0]-sk.shape[0])),(0,max(0,d.shape[1]-sk.shape[1]))),mode='edge')[:d.shape[0],:d.shape[1]]; d=np.where(bad,0,d-sk); G=gaussian_filter(d,1.7); sd=1.48*np.median(abs(G[~bad]-np.median(G[~bad]))); X,Y=w.all_world2pix(ra+GE/3600/np.cos(np.radians(de)),de+GN/3600,0); ok=ok_(bad); return map_coordinates(G/sd,[Y-y0,X-x0],order=1,cval=np.nan),map_coordinates(ok.astype(float),[Y-y0,X-x0],order=0,cval=0)>.5
Z=[]; print('Data: predictions'); 
for r,t in EX:
    U=C.at(t,'decam'); m=U.mean(1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; E,N=f.offsets(U,ra,de); near=f.legacy_at(ra,de); me=[q for q in near if q[1]==r]; print(r,'%.6f %.6f'%(ra,de),me,'exposures here',len(near),flush=True); Z.append(snm(me[0][0],ra,de)); 
    if r==EX[0][0]: ra0,de0=ra,de; cv=np.cov(E,N)+np.eye(2)*.1**2; oth=[q for q in near if q[1][4:10]!='240130']
iv=np.linalg.inv(cv); L=np.sqrt(np.linalg.eigvalsh(cv)[::-1]); lim=max(5.99,(.5/L[1])**2); 
def chi(x,y):
    U_=np.linalg.eigh(cv); l,v=U_; a=x*v[0,1]+y*v[1,1]; b=x*v[0,0]+y*v[1,0]; return (a**2/l[1]/5.99+b**2/max(l[0]*5.99,.5**2))
S_=(Z[0][0]+Z[1][0])/np.sqrt(2); S_/=1.48*np.nanmedian(abs(S_)); print('ellipse 1 sigma %.2f x %.2f'%tuple(L),'other nights',len(oth))
OT=[(q[1],snm(q[0],ra0,de0)) for q in oth]; OT=[(a,*b) for a,b in OT if b is not None]
zz=np.nan_to_num(S_); j,i=np.where((zz==maximum_filter(zz,5))&(zz>=4)); x,y=GE[j,i],GN[j,i]; rows=[]
for k in range(len(j)):
    w=np.hypot(GE-x[k],GN-y[k])<.5; v=[(a[4:10],float(np.nanmax(b[w]))) for a,b,c in OT if c[w].all()]; one=[float(q[0][j[k],i[k]]) for q in Z]; rows.append((x[k],y[k],zz[j[k],i[k]],one,v,zz[j[k],i[k]]>=5 and len(v)>=3 and max(q[1] for q in v)<3.5 and min(one)>=2.5))
print('sources S/N>=4 in the sum',len(rows),'lone',sum(r[5] for r in rows)); rng=np.random.default_rng(1); c=0; tr=rng.uniform(-38,38,(400,2)); tr=tr[chi(*tr.T)>3][:200]; c=sum(any(r[5] and chi(r[0]-a,r[1]-b)<1 for r in rows) for a,b in tr); print('shifted ellipses that pass',c,'of',len(tr))
for r in sorted(rows,key=lambda r:chi(r[0],r[1])):
    if chi(r[0],r[1])<2.5: print('   E %.2f N %.2f inside %.2f S/N %.1f single %s other nights %s RA %.6f Dec %.6f'%(r[0],r[1],chi(r[0],r[1]),r[2],np.round(r[3],1),[(a,round(b,1)) for a,b in r[4]],ra0+r[0]/3600/np.cos(np.radians(de0)),de0+r[1]/3600),'PASS' if r[5] and chi(r[0],r[1])<1 else '')
np.savez(D+'dr11.npz',S=S_,GE=GE,GN=GN)

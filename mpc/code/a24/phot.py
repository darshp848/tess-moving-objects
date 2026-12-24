"""Magnitudes against Pan-STARRS DR2 mean PSF magnitudes, same band, stars of the same chip with g-r 0.3 to 1.2, value taken at g-r 0.7. Only north of Dec -30."""
from run import *
D=json.load(open(W+'places.json'))['positions']; M={}
for o in D:
    if o['dec']<-30: continue
    F=Frame(o['id']); P=build(F)[0]; b=o['filt']; t=np.genfromtxt(f.ps1(o['ra'],o['dec']),delimiter=',',names=True); m,e,g,r,k,n=(t[c] for c in(b+'MeanPSFMag',b+'MeanPSFMagErr','gMeanPSFMag','rMeanPSFMag','rMeanKronMag',b+'MeanPSFMagNpt')); x,y=F.w.all_world2pix(t['raMean'],t['decMean'],0,quiet=True); u=np.isfinite(x)&(x>25)&(x<2020)&(y>25)&(y<4068)&(m>15)&(m<20.8)&(e>0)&(e<.05)&(abs(r-k)<.08)&(n>=4)&(g>0)&(g-r>.3)&(g-r<1.2); Z=[]
    for j in np.where(u)[0]:
        d=np.hypot(x-x[j],y-y[j]); d[j]=99; X,Y=int(x[j]),int(y[j]); q=np.s_[Y-4:Y+5,X-4:X+5]
        if (d<3*F.f).any() or F.bad[q].any() or F.a[q].max()>.6*F.sat: continue
        v=pfit(F,P,x[j],y[j])
        if v is None or v[6]>5 or v[2]/v[3]<20 or np.hypot(v[0]-x[j],v[1]-y[j])>4: continue
        Z.append((m[j]+2.5*np.log10(v[2]),g[j]-r[j]))
    Z=np.array(Z); u=np.ones(len(Z),bool)
    for _ in range(8): c=np.polyfit(Z[u,1]-.7,Z[u,0],1); q=Z[:,0]-np.polyval(c,Z[:,1]-.7); s=max(rob(q[u]),.008); u=abs(q)<3*s
    if u.sum()<10: print(o['image'],'only',u.sum(),'stars'); continue
    sn=o['sn']; M[o['image']]=dict(mag=float(c[1]-2.5*np.log10(o['flux'])),mag_err=float(np.sqrt((1.0857/sn)**2+s**2/u.sum()+(.3*c[0])**2+.02**2)),n=int(u.sum()),scatter=float(s),slope=float(c[0])); print(o['image'],b,M[o['image']],flush=True)
json.dump(M,open(W+'phot.json','w'),indent=1)

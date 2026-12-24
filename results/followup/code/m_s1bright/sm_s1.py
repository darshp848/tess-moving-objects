"""SkyMapper 20 Aug 2018 with the region of the S1 track alone (cloud1): all peaks over S/N 3.5 inside, star at 12 arcsec taken off in rings."""
from look import *; from scipy.ndimage import gaussian_filter,maximum_filter
X=np.load(D+'out/cloud1.npz')['X']
for im in ('20180820113754-15','20180820113954-15'):
    q=json.load(open(D+f'out/look_{im}.json')); r2,d2=q['place']; a,w,h=smcut.get(im,r2,d2,.1); r0,d0,sd,pa,cv=region(X,q['mjd'],'skymapper'); al,dl=sky(X,[q['mjd']],'skymapper'); r0,d0=np.median(al),np.median(dl); cv=cv*2.25+np.eye(2); iv=np.linalg.inv(cv); s=det.flat(a); fw=q['cal']['fwhm']; e0,n0=(11.7,-3.1); xs,ys=[float(v) for v in w.all_world2pix(r2+e0/3600/np.cos(np.radians(d2)),d2+n0/3600,0)]; yy,xx=np.indices(s.shape); r=np.hypot(xx-xs,yy-ys); m=s.copy()
    for k in range(0,60): u=(r>=k-.5)&(r<k+.5); m[u]-=np.median(s[u])
    sg=fw/2.355; n=det.smap(a,w,fw)[2]; S=gaussian_filter(m,sg)*(4*np.pi*sg**2)/n; ra,de=w.all_pix2world(xx,yy,0); E,N=det.off(ra,de,r0,d0); c=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=c<5.99; cl=ins&(r>12); pk=(S==maximum_filter(S,7))&cl&(S>2.5)
    print(im,q['band'],'S1-only place %.5f %.5f'%(r0,d0),'95%% region %.1f x %.1f arcsec'%tuple(2.4477*np.sqrt(np.linalg.eigvalsh(cv))),'clear of the star %.2f'%(cl.sum()/ins.sum()),'5 sigma at %.2f'%q['cal']['depth5'],'highest S/N %.1f'%S[cl].max(),'at',[(round(float(E[j,i]),1),round(float(N[j,i]),1),'px from star %.0f'%r[j,i]) for j,i in [np.unravel_index(np.where(cl,S,-99).argmax(),S.shape)]],'beyond 10 arcsec of the star: %.1f'%np.where(cl&(r>20),S,-99).max(),'peaks',[(round(float(E[j,i])),round(float(N[j,i])),round(float(S[j,i]),1)) for j,i in zip(*np.where(pk))])
    for fw2 in (12,20): sg2=fw2; print
from scipy.ndimage import maximum_filter

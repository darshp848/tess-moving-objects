"""Best S/N inside the region of 20 August 2018 after the wing of the 14.5 mag star is taken off (median in rings), i and z."""
from look import *
for im in ('20180820113754-15','20180820113954-15'):
    q=json.load(open(D+f'out/look_{im}.json')); r0,d0=q['place']; a,w,h=smcut.get(im,r0,d0,.1); s=det.flat(a); fw=q['cal']['fwhm']; e0,n0=(11.7,-3.1); xs,ys=[float(v) for v in w.all_world2pix(r0+e0/3600/np.cos(np.radians(d0)),d0+n0/3600,0)]; yy,xx=np.indices(s.shape); r=np.hypot(xx-xs,yy-ys); m=s.copy()
    for k in range(0,60): u=(r>=k-.5)&(r<k+.5); m[u]-=np.median(s[u])
    from scipy.ndimage import gaussian_filter
    sg=fw/2.355; n=det.smap(a,w,fw)[2]; S=gaussian_filter(m,sg)*(4*np.pi*sg**2)/n; X=np.load(D+'out/cloud2.npz')['X']; _,_,_,_,cv=region(X,q['mjd'],'skymapper'); cv=cv*2.25+np.eye(2); iv=np.linalg.inv(cv); ra,de=w.all_pix2world(xx,yy,0); E,N=det.off(ra,de,r0,d0); c=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=(c<5.99); cl=ins&(r>12)
    k=np.where(cl,S,-99).argmax(); j,i=np.unravel_index(k,S.shape); print(im,'share of region more than 6 arcsec from the star %.2f'%(cl.sum()/ins.sum()),'best S/N there %.1f at E %.1f N %.1f'%(S[j,i],E[j,i],N[j,i]),'S/N map sd in 40-100 arcsec ring %.2f'%S[(np.hypot(E,N)>40)&(np.hypot(E,N)<100)].std(),'S/N for i 19.6, 19.85:',[round(5*10**(.4*(q['cal']['depth5']-v)),1) for v in (19.6,19.85)])

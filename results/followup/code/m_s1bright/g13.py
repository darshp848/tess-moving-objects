"""TEST G1 and G3."""
import json,gc,sys; from orb import *; import dec,det,dlook; from cenF import one
from fit2 import region
J={q['image']:q for q in json.load(open(D+'out/predG.json'))}; rng=np.random.default_rng(5); X=np.load(D+'out/cloudG2.npz')['X']; mode=sys.argv[1]
def snat(k,ra,de,rad):
    x,y=k['w'].all_world2pix(ra,de,0); x=np.atleast_1d(x); y=np.atleast_1d(y); H,W=k['shape']; r=int(np.ceil(rad/.262)); yy,xx=np.mgrid[-r:r+1,-r:r+1]; dk=np.hypot(yy,xx)*.262<=rad; o=[]
    for a,b in zip(x,y):
        a,b=int(round(float(a))),int(round(float(b)))
        if not(r+5<a<W-r-5 and r+5<b<H-r-5) or k['bad'][b-4:b+5,a-4:a+5].any(): o.append(np.nan); continue
        o.append(float(k['sn'][b-r:b+r+1,a-r:a+r+1][dk].max()))
    return np.array(o)
if mode=='sep19':
    q=J['c4d_170919_000827']; c=q['chips'][0]; print(one(q['image'],'g',c,q['ra'],q['dec'],rad=1.0)); k=dlook.cat(c); H,W=k['shape']; z=dlook.zpc(c,q['ra'],q['dec'],'g'); print('zero point',z); s=snat(k,q['ra'],q['dec'],1.)[0]; V=[]
    from scipy.ndimage import binary_dilation
    src=binary_dilation(k['sn']>8,iterations=12)
    while len(V)<1000:
        x,y=rng.integers(30,W-30),rng.integers(30,H-30)
        if src[y,x] or k['bad'][y-6:y+7,x-6:x+7].any(): continue
        V.append(k['sn'][y-3:y+4,x-3:x+4][np.hypot(*np.mgrid[-3:4,-3:4])*.262<=1].max())
    V=np.array(V); print('19 Sep g: S/N within 1 arcsec %.2f, chance median %.2f, p = %.3f; expected S/N for g 23.6 to 24.1: %.1f to %.1f'%(s,np.median(V),(V>=s).mean(),5*10**(.4*(z['depth5']-23.6)),5*10**(.4*(z['depth5']-24.1))))
if mode=='jun19':
    q=J['c4d_190628_070202']; c=q['chips'][0]; k=dlook.cat(c,3.5); r0,d0,sd,pa,cv=region(X,q['mjd'],'decam'); cv=cv+np.eye(2)*.04; iv=np.linalg.inv(cv); z=dlook.zpc(c,r0,d0,'g'); print('region %.1f x %.1f arcsec'%tuple(2.4477*np.sqrt(np.linalg.eigvalsh(cv))),'pa %.0f'%pa,'depth',round(z['depth5'],2),'expected S/N g 23.6 to 24.5: %.1f to %.1f'%(5*10**(.4*(z['depth5']-23.6)),5*10**(.4*(z['depth5']-24.5)))); P=k['P']; E,N=det.off(np.array([p['ra'] for p in P]),np.array([p['dec'] for p in P]),r0,d0); chi=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; I=[(round(float(E[i]),1),round(float(N[i]),1),round(float(P[i]['sn']),1),round(float(P[i]['ra']),5),round(float(P[i]['dec']),5),round(float(z['zp']-2.5*np.log10(P[i]['flux'])),2)) for i in np.where(chi<5.99)[0]]; print('sources of S/N > 3.5 inside:',I); O=[(c2,e2) for c2,e2 in dec.exps(r0,d0) if e2[4:10]!='190628']; dlook.CAT.clear(); gc.collect()
    for c2,e2 in O[:4]:
        k2=dlook.cat(c2); print('  other night',e2,[round(float(v),1) for v in snat(k2,[i[3] for i in I],[i[4] for i in I],1.)] if I else ''); dlook.CAT.clear(); gc.collect()

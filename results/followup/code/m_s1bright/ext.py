"""TEST E. Masked, smoothed maps of one DECam chip in the region; shifted regions; injections. ext.py IMAGE CHIP BAND"""
import sys,json; from orb import *; import dec,det; from scipy.ndimage import gaussian_filter,binary_dilation,map_coordinates
from astropy.io import fits; from astropy.wcs import WCS; from dlook import zpc,cat
im,chip,band=sys.argv[1:4]; pname=sys.argv[4] if len(sys.argv)>4 else 'cloud2'; q=[x for x in json.load(open(D+f'out/pred_{pname}.json')) if x['image']==im][0]; cv=np.array(q['cov']); iv=np.linalg.inv(cv); r0,d0=q['ra'],q['dec']; cd=np.cos(np.radians(d0)); k=cat(chip); a,w,h=dec.load(chip); z=zpc(chip,r0,d0,band); s=det.flat(a); B=4; ps=.262*B
H,W=[(v//B)*B for v in s.shape]
# mask from the image itself
yy,xx=np.indices((H//B,W//B)); ra,de=w.all_pix2world(xx.ravel()*B+1.5,yy.ravel()*B+1.5,0)
m1=k['sn']>4; m1=binary_dilation(m1,iterations=6)
for p in k['P']:
    mg=z['zp']-2.5*np.log10(p['flux'])
    if mg<18: R_=(4+3*(18-mg))/.262; x0,x1,y0,y1=[int(v) for v in (max(0,p['x']-R_),p['x']+R_+1,max(0,p['y']-R_),p['y']+R_+1)]; Y_,X_=np.ogrid[y0:min(y1,s.shape[0]),x0:min(x1,s.shape[1])]; m1[y0:y1,x0:x1]|=np.hypot(X_-p['x'],Y_-p['y'])<R_
Mb=m1[:H,:W].reshape(H//B,B,W//B,B).mean((1,3))>.3; bad=(~np.isfinite(a)|(a==0))[:H,:W]; sb=s[:H,:W].copy(); n1=1.48*np.median(abs(sb-np.median(sb))); bad|=m1[:H,:W]; sb[bad]=0; g=(~bad).reshape(H//B,B,W//B,B).sum((1,3)); f=sb.reshape(H//B,B,W//B,B).sum((1,3)); good=(~Mb)&(g>8); print(im,chip,band,{k_:round(v,3) for k_,v in z.items()},'good share after mask %.2f'%good.mean())
E,N=det.off(ra,de,r0,d0); E=E.reshape(yy.shape); N=N.reshape(yy.shape); chi=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=chi<5.99; print('region on this chip, share of the ellipse %.2f, after mask %.2f'%(ins.sum()*ps*ps/(np.pi*5.99*np.sqrt(np.linalg.det(cv))),(ins&good).sum()/max(ins.sum(),1)))
def maps(F,fw):
    sg=fw/2.355/ps; v=np.where(good,F/np.maximum(g,1)*B*B,0); a_=gaussian_filter(v,sg); b_=gaussian_filter(good.astype(float),sg); G=a_/np.maximum(b_,1e-3); o=b_>.35; m=np.median(G[o]); return np.where(o,G-m,np.nan),o,sg
rng=np.random.default_rng(3); J,I=np.where(ins); jc,ic=int(J.mean()),int(I.mean()); res=dict(image=im,chip=chip)
for fw in (3,6,12,20):
    G,o,sg=maps(f,fw); n=1.48*np.nanmedian(abs(G)); S=G/n; best=np.nanmax(np.where(ins,S,np.nan)); jb,ib=np.unravel_index(np.nanargmax(np.where(ins,S,np.nan)),S.shape); sh=[]; t=0
    while len(sh)<60 and t<4000:
        t+=1; dj,di=rng.integers(-H//B,H//B),rng.integers(-W//B,W//B); j,i=J+dj,I+di; u=(j>=0)&(j<S.shape[0])&(i>=0)&(i<S.shape[1])
        if u.mean()<.7 or (chi[j[u],i[u]]<5.99).mean()>.1: continue
        sh.append(np.nanmax(S[j[u],i[u]]))
    sh=np.sort(sh); # injections: Gaussian source of FWHM fw, matched filter gives peak F/(4 pi sg^2)
    lim=z['zp']-2.5*np.log10(5*n*4*np.pi*sg**2); rec={}
    P=[(j,i) for j,i in zip(rng.integers(20,S.shape[0]-20,400),rng.integers(20,S.shape[1]-20,400)) if good[j,i]][:60]
    for mag in (20.,20.5,21.,21.5,22.):
        F=10**(.4*(z['zp']-mag)); c=0
        for j,i in P: c+=(S[j,i]+F/(4*np.pi*sg**2)*1.0/n if np.isfinite(S[j,i]) else 0)>max(5,sh[-3] if len(sh) else 5)
        rec[mag]=round(c/len(P),2)
    print('  FWHM %d arcsec: best S/N in region %.1f at E %.0f N %.0f; %d shifted regions: median %.1f, third largest %.1f, %d at least as large; 5 sigma total %s %.2f; recovered above both limits %s'%(fw,best,E[jb,ib],N[jb,ib],len(sh),np.median(sh) if len(sh) else np.nan,sh[-3] if len(sh)>2 else np.nan,(sh>=best).sum(),band,lim,rec)); res[fw]=dict(best=float(best),E=float(E[jb,ib]),N=float(N[jb,ib]),nshift=len(sh),ge=int((sh>=best).sum()),third=float(sh[-3]) if len(sh)>2 else None,lim5=float(lim),rec=rec)
    if fw==6: np.savez_compressed(D+f'out/ext_{im}_{chip}.npz',S=S.astype('f4'),ins=ins)
json.dump(res,open(D+f'out/ext_{im}_{chip}.json','w'),default=float)

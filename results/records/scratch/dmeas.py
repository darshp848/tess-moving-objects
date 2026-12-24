S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,re,io,os,numpy as np; sys.path.insert(0,S+'tools/b'); import archives as A
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter,maximum_filter,map_coordinates; import warnings; warnings.filterwarnings('ignore')
for x in json.load(open(S+'dec3.json')):
    try: a,w,zp=A.cut_decam(x,150)
    except Exception as e: print(x['image'][:17],'no cutout'); continue
    f=S+f"coadd_{x['image'][:17]}.fits"
    if not os.path.exists(f): open(f,'wb').write(A.get('https://www.legacysurvey.org/viewer/fits-cutout',dict(ra=f"{x['ra']:.5f}",dec=f"{x['dec']:.5f}",layer='ls-dr10',pixscale=.262,size=640,bands='griz'),timeout=90).content)
    H=fits.open(f)[0]; cw=WCS(H.header).celestial; ce=np.nan_to_num(np.sum(np.nan_to_num(H.data),0)); yy,xx=np.indices(a.shape); r,d=w.all_pix2world(xx,yy,0); X,Y=cw.all_world2pix(r,d,0); C=map_coordinates(ce,[Y,X],order=1); I=map_coordinates(np.nan_to_num(H.data[2]),[Y,X],order=1)
    a=a-np.nanmedian(a); a=np.nan_to_num(a); sg=1.7; G=gaussian_filter(a,sg); sd=1.48*np.median(abs(G-np.median(G))); sn=G/sd; Cs=gaussian_filter(C,sg); cs=Cs/(1.48*np.median(abs(Cs-np.median(Cs)))); Is=gaussian_filter(I,sg)
    st=(sn>25)&(sn==maximum_filter(sn,9))&(Is>0); ratio=np.median(G[st]/Is[st]) if st.any() else np.nan       # image units per nanomaggy
    pk=(sn==maximum_filter(sn,7))&(sn>4.5); c=np.cos(np.radians(x['dec'])); sel=np.array(x['sel']); ex=(sel[0]-x['ra'])*c*3600; ey=(sel[1]-x['dec'])*3600
    flux=G*4*np.pi*sg**2/ratio; mag=lambda v:22.5-2.5*np.log10(max(v,1e-9)); print(x['image'][:17],'day',round(x['day'],2),x['filt'],a.shape,'stars',st.sum(),'5 sigma i approx',round(mag(5*sd*4*np.pi*sg**2/ratio),2),'peaks',pk.sum(),'not in coadd (<4 sigma there):',(pk&(cs<4)).sum())
    for y,q in sorted(zip(*np.where(pk)),key=lambda t:-sn[t]):
        dx,dy=(r[y,q]-x['ra'])*c*3600,(d[y,q]-x['dec'])*3600
        if cs[y,q]<8 or np.hypot(dx,dy)<6: print('   dx %.1f dy %.1f S/N %.1f coadd S/N %.1f i %.2f  RA %.5f Dec %.5f  nearest allowed orbit %.1f arcsec'%(dx,dy,sn[y,q],cs[y,q],mag(flux[y,q]),r[y,q],d[y,q],np.hypot(ex-dx,ey-dy).min()))
    np.savez(S+'dm_'+x['image'][:17],sn=sn,r=r,d=d,cs=cs)

import sys,pickle,json,io,glob,os,numpy as np,requests; sys.path.insert(0,'/home/user/tess-moving-objects')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as U
from search import orbit,known; from scipy.ndimage import map_coordinates,gaussian_filter; import warnings; warnings.filterwarnings('ignore')
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+sys.argv[1]+'.pkl','rb')); T0=2457000+P['t0']; O=orbit.Orbits(P['bary'],P['jd'],T0-10,T0+130); loc=EarthLocation.from_geodetic(-155.4689*U.deg,19.8253*U.deg,4204*U.m); mj0=T0-2400000.5
def cloud(mj):
    t=Time(mj,format='mjd',scale='utc'); jd=t.tdb.jd; ob=known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU+loc.get_gcrs_posvel(t)[0].xyz.to_value(U.au); return known.unit2sky(O.seen(jd,ob)[0])
# Gaia stars for the astrometry
f=S+'gaia_p3.csv'
if not os.path.exists(f):
    q="SELECT RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag FROM \"I/355/gaiadr3\" WHERE RA_ICRS BETWEEN 197.0 AND 197.7 AND DE_ICRS BETWEEN 22.5 AND 23.35 AND Gmag BETWEEN 15.5 AND 20.5"
    r=requests.post('https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=(10,90)); r.raise_for_status(); open(f,'w').write(r.text)
G=np.genfromtxt(f,delimiter=',',names=True); G=G[np.isfinite(G['pmRA'])]; print('Gaia stars',len(G)); out=[]
for fn in sorted(glob.glob(S+'cfht/2*.fits')):
    H=fits.open(fn); i=os.path.basename(fn)[:7]; h0=H[0].header if H[0].header.get('MJD-OBS') else H[1].header; mj=h0['MJD-OBS']+h0['EXPTIME']/2/86400; ra,de=cloud(mj); yr=(mj-57388.5)/365.25; row=None
    for x in H:
        if x.data is None: continue
        w=WCS(x.header); X,Y=w.all_world2pix(ra,de,0); ny,nx=x.data.shape; on=(X>5)&(X<nx-6)&(Y>5)&(Y<ny-6); gx,gy=w.all_world2pix(G['RA_ICRS']+G['pmRA']*yr/3.6e6/np.cos(np.radians(G['DE_ICRS'])),G['DE_ICRS']+G['pmDE']*yr/3.6e6,0); k=np.where((gx>25)&(gx<nx-26)&(gy>25)&(gy<ny-26))[0]
        A=x.data.astype('f4'); dx=[];fw=[]
        for j in k:
            a,b=int(round(gx[j])),int(round(gy[j])); s=A[b-12:b+13,a-12:a+13]; s=s-np.median(np.r_[s[0],s[-1],s[:,0],s[:,-1]])
            if s.max()>30000 or s.max()<8*1.48*np.median(abs(A[b-20:b+21,a-20:a+21]-np.median(A[b-20:b+21,a-20:a+21]))): continue
            yy,xx=np.mgrid[-12:13,-12:13]; cx=cy=0.
            for _ in range(15): g=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*2.5**2))*s; t=g.sum(); cx,cy=cx+2*((g*(xx-cx)).sum()/t),cy+2*((g*(yy-cy)).sum()/t)
            if np.hypot(cx,cy)<8: dx.append((a+cx-gx[j],b+cy-gy[j])); r=np.hypot(xx-cx,yy-cy); fw.append(2*np.sqrt((s>s[r<1.5].max()/2)[r<10].sum()/np.pi))
        dx=np.array(dx).reshape(-1,2); m=np.median(dx,0) if len(dx)>2 else np.zeros(2); sd=1.48*np.median(np.abs(dx-m),0) if len(dx)>2 else [np.nan]*2
        out.append(dict(id=i,ext=x.header.get('EXTNAME'),mjd=mj,day=mj-mj0,exp=h0['EXPTIME'],on=float(on.mean()),nstar=len(dx),off=m.tolist(),sd=[float(v) for v in sd],fwhm=float(np.median(fw)*.186) if fw else None,zp=h0['PHOT_C']+h0['PHOT_K']*(h0['AIRMASS']-1)))
        if on.any(): print(i,x.header.get('EXTNAME'),'day %.2f exp %.0f share on chip %.2f stars %d offset px %.2f %.2f scatter %.2f %.2f fwhm %s'%(mj-mj0,h0['EXPTIME'],on.mean(),len(dx),*m,*sd,out[-1]['fwhm'] and round(out[-1]['fwhm'],2)),flush=True)
json.dump(out,open(S+'cfht_meta.json','w'))

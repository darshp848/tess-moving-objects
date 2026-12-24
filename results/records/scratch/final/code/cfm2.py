import numpy as np,sep,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from tap import tap
h=fits.open('../cfht/3029596o.fits'); q=h['ccd08']; a=np.ascontiguousarray(q.data.astype(float)); w=WCS(q.header); print({k:q.header.get(k) for k in ('DATE','HSTTIME','LST-OBS','HA','TELSTAT','SHUTTER','TELALT','AIRMASS','CMMTOBS','CMMTSEQ','ETIME','DOMEAZ','SUNALT','OBSERVER','RA_DEG','DEC_DEG')}); 
b=sep.Background(a); s=a-b.back(); o=sep.extract(s,3,err=b.globalrms); print(len(o),'detections, sizes',np.percentile(np.sqrt(o['a']*o['b']),[10,50,90]))
G=tap("SELECT ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(202.654,20.320,0.035)) AND phot_g_mean_mag<20",'https://gea.esac.esa.int/tap-server/tap/sync',60)
gx,gy=w.all_world2pix([float(g['ra']) for g in G],[float(g['dec']) for g in G],0)
# cross-correlate offsets
dx=(o['x'][:,None]-gx).ravel(); dy=(o['y'][:,None]-gy).ravel(); H,xe,ye=np.histogram2d(dx,dy,bins=[np.arange(-150,151,6)]*2); i=np.unravel_index(H.argmax(),H.shape); print('gaia',len(G),'peak',H.max(),xe[i[0]],ye[i[1]],'next',np.sort(H.ravel())[-4:])

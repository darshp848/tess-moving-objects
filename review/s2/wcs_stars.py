"""Does the SPOC WCS put Gaia stars where they are in the strip? Centroid minus WCS-predicted position, near the track."""
import sys,json,io,numpy as np,requests
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from tess_fit import W,btjd,D,X0,Y0,m
from astropy.table import Table
from scipy.optimize import curve_fit
raw=np.load(D+'strip.npy'); mk=json.load(open(D+'meta.json')); keep={x['key'] for x in m}; idx=[i for i,x in enumerate(mk) if x['key'] in keep]
out=[]
import os
f=D+'gaia.vot'
if not os.path.exists(f):
    q="SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag,phot_rp_mean_mag FROM gaiadr3.gaia_source WHERE phot_g_mean_mag<14.5 AND ra BETWEEN 351.0 AND 355.6 AND dec BETWEEN -18.9 AND -16.6"
    r=requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='votable',QUERY=q),timeout=300,headers={'User-Agent':'python-requests'}); open(f,'wb').write(r.content)
g=Table.read(f); print(len(g),'Gaia stars')
for lab,sel in (('early',slice(0,40)),('middle',slice(len(idx)//2-20,len(idx)//2+20)),('late',slice(-40,None))):
    ii=idx[sel]; img=np.median(raw[ii],0); k=m.index(next(x for x in m if x['key']==mk[ii[len(ii)//2]]['key'])); w=W[k]
    yr=(2457000+btjd[k]-2457389.0)/365.25      # years from 2016.0
    ra=g['ra']+g['pmra'].filled(0)*yr/3.6e6/np.cos(np.radians(g['dec'])); dec=g['dec']+g['pmdec'].filled(0)*yr/3.6e6
    xy=w.all_world2pix(np.c_[ra,dec],0,quiet=True); x=xy[:,0]-X0; y=xy[:,1]-Y0
    ins=(x>6)&(x<img.shape[1]-7)&(y>6)&(y<img.shape[0]-7)&(g['phot_g_mean_mag']>9.5)&(g['phot_g_mean_mag']<13.3)
    res=[]
    for j in np.where(ins)[0]:
        # isolated: no other star within 4 px brighter than G+2.5
        dd=np.hypot(x-x[j],y-y[j]); nb=(dd<4.5)&(dd>0)&(g['phot_g_mean_mag']<g['phot_g_mean_mag'][j]+3)
        if nb.any(): continue
        ix,iy=int(round(x[j])),int(round(y[j])); st=img[iy-3:iy+4,ix-3:ix+4].astype(float); st=st-np.median(img[iy-6:iy+7,ix-6:ix+7])
        gy,gx=np.mgrid[-3:4,-3:4]
        try:
            p,_=curve_fit(lambda X,A,x0,y0,s,b:(A*np.exp(-((X[0]-x0)**2+(X[1]-y0)**2)/2/s**2)+b),(gx.ravel(),gy.ravel()),st.ravel(),[st.max(),0,0,.9,0])
        except Exception: continue
        if abs(p[1])>1.5 or abs(p[2])>1.5 or not .5<abs(p[3])<1.5: continue
        res.append((x[j]+X0-44,y[j]+Y0,ix+p[1]-x[j],iy+p[2]-y[j],g['phot_g_mean_mag'][j]))
    res=np.array(res); print(lab,'BTJD %.2f'%btjd[k],len(res),'isolated stars G 9.5-13.3 in the strip')
    for a,b in ((1200,1400),(1400,1500),(1500,1600),(1600,1700),(1700,1900)):
        s=(res[:,0]>=a)&(res[:,0]<b)
        if s.sum()>3: print('   trimmed x %d-%d: n %d  centroid minus WCS: dx %+.3f +- %.3f  dy %+.3f +- %.3f px'%(a,b,s.sum(),np.median(res[s,2]),1.25*np.std(res[s,2])/np.sqrt(s.sum()),np.median(res[s,3]),1.25*np.std(res[s,3])/np.sqrt(s.sum())))
    out.append(dict(when=lab,btjd=float(btjd[k]),n=len(res),dx=float(np.median(res[:,2])),dy=float(np.median(res[:,3]))))
json.dump(out,open('/home/user/tess-moving-objects/review/s2/wcs_stars.json','w'),indent=1)

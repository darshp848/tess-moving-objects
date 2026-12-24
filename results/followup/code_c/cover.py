# every DECam exposure near the path between MJD 58330 and 58520: CCDs (ls_dr11) or whole field (nsc_dr2), tested against the orbit cloud at mid-exposure
from orb import *; import requests,io,pickle,pandas as pd,os
def q(s,f):
    import time
    for k in range(5):
        if os.path.exists(f): break
        r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s,MAXREC=400000),timeout=(10,300)); 
        if r.ok and '<VOTABLE' not in r.text[:200]: open(f,'w').write(r.text)
        else: print('retry',r.status_code,r.text[-300:],flush=True); time.sleep(20)
    return pd.read_csv(f)
c=q("select image_filename,ccdname,expnum,filter,exptime,mjd_obs,fwhm,psfdepth,ccdzpt,ccd_cuts,ra0,dec0,ra1,dec1,ra2,dec2,ra3,dec3 from ls_dr11.ccds_annotated where camera='decam' and mjd_obs between 58330 and 58520 and ra between 14 and 30 and dec between -3 and 4",'../ls11.csv')
n=q("select exposure,expnum,mjd,ra,dec,filter,exptime,depth95,fwhm from nsc_dr2.exposure where instrument='c4d' and mjd between 58330 and 58520 and ra between 12 and 32 and dec between -4 and 5 order by mjd",'../nsc.csv')
print(len(c),c.expnum.nunique(),len(n),n.mjd.max(),c.mjd_obs.max())
t=track(); D,P,el=cloud(t,1500,seed=1)
from matplotlib.path import Path as MP
out=[]
for e,g in c.groupby('expnum'):
    m=g.mjd_obs.iloc[0]+g.exptime.iloc[0]/2/86400; s=sky(D,P[::3],[m],'decam')[:,0]; f=0; w=[]
    for _,r in g.iterrows():
        k=MP([(r[f'ra{i}'],r[f'dec{i}']) for i in range(4)]).contains_points(s).mean()
        if k>0: f+=k; w.append((r.ccdname,round(k,2),round(r.psfdepth,2),r.ccd_cuts))
    if f>0: out.append(('ls11',e,g.image_filename.iloc[0].split('/')[-1],m,g['filter'].iloc[0],g.exptime.iloc[0],round(g.fwhm.median(),2),round(f,2),w,s.mean(0).round(4).tolist()))
have={o[1] for o in out}
for _,r in n.iterrows():
    m=r.mjd+r.exptime/2/86400; s=sky(D,P[::3],[m],'decam')[:,0]; d=np.hypot(s[:,0]-r.ra,s[:,1]-r.dec); f=(d<1.05).mean()
    if f>0 and r.expnum not in have: out.append(('nsc',r.expnum,r.exposure,m,r['filter'],r.exptime,r.fwhm,round(f,2),r.depth95,s.mean(0).round(4).tolist()))
out.sort(key=lambda o:o[3])
for o in out: print(*o)
pickle.dump(out,open('../cover.pkl','wb'))

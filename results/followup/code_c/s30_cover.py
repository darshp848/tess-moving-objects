"""DECam chips (ls_dr11.ccds_annotated) and raw exposures (ivoa_raw) that hold part of the cloud. Lists only."""
import s30_orb as orb,sys,numpy as np,pandas as pd; from matplotlib.path import Path
sys.path.insert(0,orb.W); from q2 import q
C=np.load(orb.W+'cloud.npy')[:1000]; c=pd.read_csv(orb.W+'ls11.csv')
for e,g in c.groupby('expnum'):
    x=g.iloc[0]; m=x.mjd_obs+x.exptime/172800; s=orb.sky(C,[orb.obs(m,'decam')])[0]; w=[]
    for _,r in g.iterrows():
        k=Path([(r[f'ra{i}'],r[f'dec{i}']) for i in range(4)]).contains_points(s.T).mean()
        if k: w.append((r.ccdname,round(k,2),round(r.psfdepth,2),r.ccd_cuts))
    print(e,x.image_filename.split('/')[-1][:27],x['filter'],x.exptime,'%.5f'%m,x.propid,'cloud %.4f %.4f'%tuple(np.median(s,1)),'exposure centre %.2f %.2f'%(g.ra0.mean(),g.dec0.mean()),w)
r=q("select fileref,exptime,mjd_obs,propid,s_ra,s_dec,prodtype,proctype,filt_str,instrument_name from ivoa_raw.raw_all where mjd_obs between 59030 and 59290 and s_ra between 12 and 32 and s_dec between -9 and 4"); print('raw',len(r)); r.to_csv(orb.W+'raw.csv',index=False)
for _,x in r.sort_values('mjd_obs').drop_duplicates('fileref').iterrows():
    s=orb.sky(C[:200],[orb.obs(x.mjd_obs+x.exptime/172800,'decam')])[0]; f=(np.hypot(s[0]-x.s_ra,s[1]-x.s_dec)<1.1).mean()
    if f>0: print(x.fileref,x.filt_str,x.exptime,'%.4f'%x.mjd_obs,x.propid,x.instrument_name,'%.3f %.3f'%(x.s_ra,x.s_dec),'share in the field %.2f'%f)

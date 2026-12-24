import json; from datetime import datetime as DT; from astropy.time import Time; from measA import LIST,D,V2; from measB import opn
I=json.load(open('/home/user/tess-moving-objects/results/followup/peak3_mpc_draft/decam_ids.json')); T={}
for k,c in LIST:
    h=opn(D+f'img/im_{c}.fits'); a,b=h[0].header,h[1].header; mid=a['MJD-OBS']+a['EXPTIME']/2/86400; m2=(Time(a['DATE-OBS'],scale='utc').mjd+a['EXPTIME']/2/86400); n=Time(I['c4d_'+k]['dateobs_center'].strip('Z')).mjd; e=(a['MJD-END']-a['MJD-OBS'])*86400-a['EXPTIME']
    T[k]=dict(mjd=m2,utc=Time(m2,format='mjd').isot,date_obs=a['DATE-OBS'],exptime=a['EXPTIME'],expnum=a['EXPNUM'],ccd=c.split('-')[1],ccdnum=b['CCDNUM'],filter=a['FILTER'],airmass=a['AIRMASS'],propid=a['PROPID'],observer=a['OBSERVER'],plver=a['PLVER'],scale=b['CD1_2']); print(k,T[k]['utc'],'MJD-OBS route - DATE-OBS route %.4f s'%((mid-m2)*86400),'END-OBS-EXPTIME %.4f s'%e,'ours-NOIRLab %.4f s'%((m2-n)*86400),'ours-v2 %.3f s'%((m2-V2[k]['mjd_mid_utc'])*86400), 'dark',a.get('DARKTIME'))
json.dump(T,open(D+'dat/times.json','w'),indent=1)

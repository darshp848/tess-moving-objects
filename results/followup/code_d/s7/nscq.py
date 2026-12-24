"""NSC DR2 measurements around the frozen predictions."""
import sys,json,requests,csv,io,numpy as np
Q=json.load(open('/home/user/data/fu/s0007_1_3_slow_1666_1976/'+sys.argv[1]))
for q in Q:
    if q['day']>330 or q['ref'] in sys.argv[2:]: continue
    R=max(8.,4*np.sqrt(max(np.linalg.eigvalsh(q['cov']))))/3600; c=np.cos(np.radians(q['de']))
    for k in range(3):
        try: t=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=f"SELECT exposure,filter,mjd,ra,dec,mag_auto,magerr_auto,fwhm,class_star FROM nsc_dr2.meas WHERE ra BETWEEN {q['ra']-R/c} AND {q['ra']+R/c} AND dec BETWEEN {q['de']-R} AND {q['de']+R}"),timeout=(10,60)).text; break
        except requests.RequestException as e: t=''
    if not t or t.lstrip().startswith('<'): print(q['ref'],'no answer',t[-200:]); continue
    M=list(csv.DictReader(io.StringIO(t))); iv=np.linalg.inv(np.array(q['cov'])+np.eye(2)*.1**2); print('==',q['ref'],q['filt'],'%.6f %.6f'%(q['ra'],q['de']),'measurements in the box',len(M),flush=True); P=np.array([[(float(m['ra'])-q['ra'])*c*3600,(float(m['dec'])-q['de'])*3600] for m in M]).reshape(-1,2)
    for m,p in zip(M,P):
        if q['ref'] in m['exposure'] and p@iv@p<25: o=[x['exposure'][4:17]+' '+x['filter'] for x,y in zip(M,P) if np.hypot(*(y-p))<1 and abs(float(x['mjd'])-float(m['mjd']))>.3]; print('   E %.2f N %.2f chi2 %.1f mag %s +- %s fwhm %s star %s; same place other nights:'%(*p,p@iv@p,m['mag_auto'],m['magerr_auto'],m['fwhm'],m['class_star']),o)

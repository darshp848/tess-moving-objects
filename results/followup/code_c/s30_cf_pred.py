import s30_orb as orb,re,requests,csv,io,numpy as np; from matplotlib.path import Path
ch=np.load(orb.W+'ch3.npy'); Q=ch[::max(1,len(ch)//1500)]
for i in ('2583273','2583274'):
    q=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',params=dict(LANG='ADQL',FORMAT='csv',QUERY=f"SELECT p.productID,p.time_bounds_lower,p.time_exposure,p.position_bounds,p.dataRelease,p.calibrationLevel FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE o.observationID='{i}' AND o.collection='CFHT'"),timeout=90).text
    for x in csv.DictReader(io.StringIO(q)):
        mj=float(x['time_bounds_lower'])+float(x['time_exposure'])/172800; s=orb.sky(Q,[orb.obs(mj,'cfht')])[0]; m=np.median(s,1); X=np.stack([(s[0]-m[0])*np.cos(np.radians(m[1])),s[1]-m[1]])*3600; C=np.cov(X)
        v=[float(z) for z in re.findall(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?',x['position_bounds'])]; p=np.array(v[:len(v)//2*2]).reshape(-1,2)
        print(x['productID'],'mid MJD %.6f'%mj,x['dataRelease'][:10],'RA %.6f Dec %.6f'%tuple(m),'cov E,N',C.round(3).tolist(),'in outline',Path(p).contains_points(m[None]),'outline',p.min(0),p.max(0),'motion arcsec/h',((orb.sky(Q[:50],[orb.obs(mj+1/24,'cfht')])[0]-s[:,:50]).mean(1)*3600).round(2))

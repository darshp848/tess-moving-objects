import json,numpy as np,glob
R=json.load(open('all.json')); T={}
for f in glob.glob('hz/*.json'):
    for a in json.load(open(f))['got']: T[f"{a['num']}_{a['exp']}"]=a
for c in('C1','C2','OUT'):
    X=[]
    for q in R:
        if q['blend'] is not False or c not in q['meas']: continue
        a=T[q['id']]; r=np.array([a['rra'],a['rde']]); v=np.hypot(*r); u=r/v; d=np.array(q['meas'][c]['d']); e=np.hypot(q['meas'][c]['e'],q['jpl1s']).mean(); X.append((d@u,d@[-u[1],u[0]],v,d[0],d[1],r[0],r[1],e,a['exp']))
    X=np.array(X); w=1/X[:,7]**2; al=X[:,0]; ts=(al*X[:,2]*w).sum()/(X[:,2]**2*w).sum()*3600; ets=(X[:,2]**2*w).sum()**-.5*3600
    p=X[:,5]>0; print(c,len(X),'along med %.3f cross med %.3f'%(np.median(al),np.median(X[:,1])),'time offset s %.1f +- %.1f'%(ts,ets),'E med for eastward %.3f (%d) westward %.3f (%d)'%(np.median(X[p,3]),p.sum(),np.median(X[~p,3]),(~p).sum()),'N',np.median(X[:,4]).round(3),'wmean E %.3f +- %.3f N %.3f'%((X[:,3]*w).sum()/w.sum(),w.sum()**-.5,(X[:,4]*w).sum()/w.sum()))
E={e['exp']:e for e in json.load(open('exp36.json'))}
from astropy.time import Time
for c in('C1','OUT'):
    r=[]
    for q in R:
        if q['blend'] is not False or c not in q['meas']: continue
        a=T[q['id']]; lst=Time(a['mjdmid'],format='mjd').sidereal_time('mean',longitude=-70.80642).deg; ha=(lst-a['ra']+180)%360-180; d=q['meas'][c]['d']; r.append((ha,d[0],d[1],a['mjdmid'],q['jpl1s'][0],a['dec'],q['V'],int(q['num']),q['meas'][c]['e'][0],a['exp']))
    r=np.array(r)
    for nm,i in(('hour angle',0),('date',3),('jpl err',4),('dec',5),('number',7)):
        m=np.median(r[:,i]); lo=r[:,i]<=m; print(c,nm,'split %.2f'%m,'E low %.3f high %.3f'%(np.median(r[lo,1]),np.median(r[~lo,1])),'N low %.3f high %.3f'%(np.median(r[lo,2]),np.median(r[~lo,2])))
    ex=np.unique(r[:,-1]); m=np.array([np.mean(r[r[:,-1]==e,1:3],0) for e in ex]); s=m.std(0,ddof=1)/len(ex)**.5; print(c,'exposure means E %.3f +- %.3f N %.3f +- %.3f (%d exposures)'%(m[:,0].mean(),s[0],m[:,1].mean(),s[1],len(ex)))

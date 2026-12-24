from env import *
s=open(SC/'vst2.py').read(); exec(s[:s.index('BR=dict')].replace('from env import *',''))
import archives as A
ra0,de0,L,W=C.middle(58555.39218); rg=C.middle(58560.38992); c=np.cos(np.radians(de0)); ex=np.array([(rg[0]-ra0)*c*3600,(rg[1]-de0)*3600]); print('expected shift r to g',ex.round(),'spread',np.round([np.ptp(np.percentile(v,[2.5,97.5])) for v in (lambda a,b,d1:( (known.unit2sky(b)[0]-known.unit2sky(a)[0])*c*3600,(known.unit2sky(b)[1]-known.unit2sky(a)[1])*3600))(C.at(58555.39218),C.at(58560.38992),0)],0))
xy=lambda t:np.c_[(t[:,0]-ra0)*c*3600,(t[:,1]-de0)*3600]; R,G=T['r'],T['g']; tr,tg=cKDTree(xy(R)),cKDTree(xy(G))
lon=lambda t,o,lo,hi:(t[:,3]>8)&(t[:,2]>lo)&(t[:,2]<hi)&(t[:,4]!=0)&(t[:,7]<.35)&(o.query(xy(t))[0]>1.2)
ur=R[lon(R,tg,18.5,22.5)]; ug=G[lon(G,tr,19.,23.3)]; print('r only',len(ur),'g only',len(ug))
def dr10(t,b):
    out=[]
    from concurrent.futures import ThreadPoolExecutor
    def q(z):
        for _ in range(4):
            try: x=Table.read(io.BytesIO(requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=z[0]-.0006,rahi=z[0]+.0006,declo=z[1]-.0005,dechi=z[1]+.0005),timeout=60).content)); return len(x) and float(max([np.max(np.array(x['flux_'+k],float)) for k in 'griz']))
            except Exception as e: er=e
        return -1
    with ThreadPoolExecutor(4) as p: return np.array(list(p.map(q,t[:,:2])),float)
# known asteroids on 13 March
def jpl(m,vl):
    p={'mpc-code':'309','obs-time':Time(m,format='mjd').utc.strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':'14-21-07','fov-dec-center':'M30-20-50','fov-ra-hwidth':'0.5','fov-dec-hwidth':'0.5','vmag-lim':vl,'two-pass':'true','suppress-first-pass':'true'}
    j=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=p,timeout=200).json(); o=[]
    for x in j.get('data_second_pass',[]):
        h_=x[1].split(':'); d=re.findall(r'[-+]?[\d.]+',x[2]); o.append((x[0],15*(float(h_[0])+float(h_[1])/60+float(h_[2])/3600),-(abs(float(d[0]))+float(d[1])/60+float(d[2])/3600),float(x[6]),float(x[7]),float(x[8])))
    return o
import re
from astropy.time import Time
for nm,t,tt,m in (('r',R,tr,58555.39218),('g',G,tg,58560.38992)):
    K=jpl(m,'22'); print(nm,'known objects V<22 in the tile',len(K)); n=0
    for k in sorted(K,key=lambda k:k[3]):
        d,i=tt.query(xy(np.array([[k[1],k[2]]]))); u=(tg if nm=='r' else tr).query(xy(np.array([[k[1],k[2]]])))[0]; print('   ',k[0].strip(),'V',k[3],'nearest listed source',round(float(d[0]),1),'arcsec mag',round(float(t[i[0],2]),2),'class',int(t[i[0],4]),'other night',round(float(u[0]),1))
best=[]
Xg=xy(ug); Xr=xy(ur)
for i,a in enumerate(Xr):
    d=Xg-a-ex; k=np.where((np.abs(d[:,0])<200)&(np.abs(d[:,1])<120))[0]
    for j in k:
        if .0<ug[j,2]-ur[i,2]<1.8: best.append((i,j,*d[j]))
print('pairs with roughly the expected motion, anywhere in the tile',len(best))
I=sorted({b[0] for b in best}); Jj=sorted({b[1] for b in best}); fr=dict(zip(I,dr10(ur[I],'r'))) if I else {}; fg=dict(zip(Jj,dr10(ug[Jj],'g'))) if Jj else {}
for i,j,dx,dy in best:
    if fr[i]<.3*10**(.4*(22.5-ur[i,2])) and fg[j]<.3*10**(.4*(22.5-ug[j,2])): print('  PAIR r',ur[i,:3].round(5),'cls',ur[i,4],'offset from region centre',Xr[i].round(),'g',ug[j,:3].round(5),'cls',ug[j,4],'d',round(dx),round(dy),'DR10 flux',fr[i],fg[j])

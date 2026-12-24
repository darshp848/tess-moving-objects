import sys,os,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from ztf import *
R='/home/user/tess-moving-objects/review/s2/'
o=json.load(open(R+'tess_orbit_robust14.json')); T0=o['T0']; JM=2458367.82; jd0,jd1=JM-16,JM+16
S=eph.Sys(jd0-10,jd1+10); orb=Orbit(o['p'],T0,jd0,jd1,S)
rows=json.load(open(D+f'list_{jd0:.1f}_{jd1:.1f}.json')); print(len(rows),'images listed',flush=True)
ok,P,jd,ra,dec,dist=run(orb,rows); res=[]
fid=np.array([rows[i]['filtercode'] for i in ok]); t=jd[ok]
print('filters',{f:int((fid==f).sum()) for f in('zg','zr','zi')},'nights',len({rows[i]['nid'] for i in ok}),'median 5-sigma depth %.2f'%np.median([p[2] for p in P]),'dist %.2f to %.2f au'%(dist[ok].min(),dist[ok].max()))
sn,fl,b=snmap(P); np.save(D+'sn_rob.npy',sn.astype('f4')); np.save(D+'fl_rob.npy',fl.astype('f4')); res.append(report(sn,fl,'robust orbit, all images'))
g=np.arange(-HALF,HALF+1); E,N=np.meshgrid(g,g)
print('global maximum of the whole map: S/N %.1f at %+d E %+d N ; map rms %.2f'%(sn.max(),E.flat[sn.argmax()],N.flat[sn.argmax()],1.4826*np.median(abs(sn-np.median(sn)))))
for nm,sel in (('g only',fid=='zg'),('r only',fid=='zr'),('before mid-sector',t<JM),('after mid-sector',t>=JM),('odd images',np.arange(len(ok))%2==1),('even images',np.arange(len(ok))%2==0)):
    s2,f2,_=snmap(P,sel); res.append(report(s2,f2,nm+f' ({int(sel.sum())})'))
for k,p in o['family'].items():
    o2=Orbit(p,T0,jd0,jd1,S); r2,d2,_=o2.ground(jd[ok]); dx=(r2-ra[ok])*np.cos(np.radians(dec[ok]))*3600; dy=(d2-dec[ok])*3600
    print('vr %s vesc: shifts E %.1f to %.1f, N %.1f to %.1f arcsec'%(k,dx.min(),dx.max(),dy.min(),dy.max())); s2,f2,_=snmap(P,None,dx,dy); res.append(report(s2,f2,f'vr {k} vesc'))
# worker B's own prediction for the same images (their code, their reported peak, d 6.38, radial speed 0)
os.environ['LEAD_DIR']='/home/user/tess-moving-objects'; sys.path[:0]=['/home/user/work-r/s2/bcode','/home/user/tess-moving-objects']
import peak_check as pc
O,T=pc.orbits(2,1,3,1545.45,1356.01,15.597,-0.767,1367.8186,6.38,6.3801,2)
el=[e for d,e in O if abs(e['epoch']-(1367.8186+56999.5-69.2/86400-d/pc.C))<1e-9]; 
import math
best=min(O,key=lambda q:abs(q[1]['e']))   # not used for choice; list all radial speeds
mjd=t-2400000.5
for d,e in O[:1]+O[len(O)//2:len(O)//2+1]+O[-1:]:
    rb,db,_=pc.ephem(e,mjd,'ztf'); dx=(rb-ra[ok])*np.cos(np.radians(dec[ok]))*3600; dy=(db-dec[ok])*3600
    print('worker B path (d %.2f, a %.1f e %.2f) minus mine: E %+.1f (%.1f to %.1f), N %+.1f (%.1f to %.1f) arcsec'%(d,e['a'],e['e'],dx.mean(),dx.min(),dx.max(),dy.mean(),dy.min(),dy.max()))
    s2,f2,_=snmap(P,None,dx,dy); res.append(report(s2,f2,f'stack on worker B path a {e["a"]:.1f}')); res[-1]['minus_mine']=[float(dx.mean()),float(dy.mean())]
json.dump(dict(results=res,n=len(ok),jd=list(map(float,t)),ra=list(map(float,ra[ok])),dec=list(map(float,dec[ok])),dist=list(map(float,dist[ok])),pid=[rows[i]['pid'] for i in ok],filt=list(fid)),open(R+'ztf_result.json','w'),indent=1)
# shape: injected point source 75 arcsec north, r 21.0
ok2,P2,*_=run(orb,rows,inj=(21.0,0.,75.),verbose=False); sn2,fl2,_=snmap(P2); np.save(D+'sn_inj.npy',sn2.astype('f4'))
def moments(m,cx,cy,r=20):
    y,x=np.mgrid[-r:r+1,-r:r+1]; q=m[cy-r:cy+r+1,cx-r:cx+r+1].copy(); k=np.unravel_index(q.argmax(),q.shape); pk=q[k]; q=np.where(q>0.5*pk,q,0)
    # connected region around the peak above half maximum
    from scipy.ndimage import label
    L,_=label(q>0); q=np.where(L==L[k],q,0); s=q.sum(); mx=(q*x).sum()/s; my=(q*y).sum()/s
    c=np.array([[(q*(x-mx)**2).sum()/s,(q*(x-mx)*(y-my)).sum()/s],[(q*(x-mx)*(y-my)).sum()/s,(q*(y-my)**2).sum()/s]]); ev,evec=np.linalg.eigh(c)
    return pk,x[k],y[k],np.sqrt(ev[1]),np.sqrt(ev[0]),np.degrees(np.arctan2(evec[0,1],evec[1,1]))%180,int((q>0).sum())
for nm,m_,cx,cy in (('source',sn,HALF,HALF),('injected point source r 21.0',sn2,HALF,HALF+75)):
    pk,px,py,a,b_,pa,npx=moments(m_,cx,cy); print(f'{nm}: peak S/N {pk:.1f} at {px:+d} E {py:+d} N of its nominal place; region above half maximum: {npx} sq arcsec, rms long axis {a:.1f}", short {b_:.1f}", long axis at PA {pa:.0f}')

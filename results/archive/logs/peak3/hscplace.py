import json,sys,re,numpy as np,geo2,hscgeo; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph
from astropy.time import Time
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
import fit; P=fit.draw(np.array(o['state']),np.array(o['cov']),300); F=eph.integrate(P,o['epoch'],2458100,2460900)
E=[('HSCA136496','2018-01-11'),('HSCA136498','2018-01-11'),('HSCA136500','2018-01-11'),('HSCA136502','2018-01-11'),('HSCA136504','2018-01-11'),('HSCA136506','2018-01-11'),('HSCA361648','2025-05-05'),('HSCA361652','2025-05-05'),('HSCA361656','2025-05-05'),('HSCA329654','2024-07-05')]
det2suf={int(v['DET-ID']):int(k[-2:])+(100 if k[:10]=='HSCA136503' else 0) for k,v in json.load(open('hsc_hdr_136502.json')).items() if v}
out=[]
for e,d in E:
    h=hscgeo.hdr(e+'57',d) or hscgeo.hdr(e+'56',d); h1=h
    j0=float(h['MJD-STR'])+2400000.5; sh=float(h['EXPTIME']); jm=j0+sh/2/86400; je=float(h['MJD-END'])+2400000.5
    ra,de=eph.sky(f,[jm],'T09'); r2,d2=eph.sky(F,[jm],'T09'); _,_,c=eph.cov(r2[:,0],d2[:,0]); ra,de=ra[0,0],de[0,0]
    A,D,a0,d0=map(np.radians,(ra,de,float(h['CRVAL1']),float(h['CRVAL2']))); q=np.sin(D)*np.sin(d0)+np.cos(D)*np.cos(d0)*np.cos(A-a0); xi=np.degrees(np.cos(D)*np.sin(A-a0)/q)*3600/.168; et=np.degrees((np.sin(D)*np.cos(d0)-np.cos(D)*np.sin(d0)*np.cos(A-a0))/q)*3600/.168
    t=np.radians(270-float(h['INST-PA'])); yN,yE=np.cos(t),np.sin(t); xE,xN=-np.cos(t),np.sin(t)      # +Y at PA t; +x_cam = W at t=0
    ua=xi*xE+et*xN; va=xi*yE+et*yN; X,Y=hscgeo.ang2fp(ua,va); best=None
    for i,g in geo2.D.items():
        w=np.radians(g['yaw']); dx,dy=X-g['x'],Y-g['y']; lx=dx*np.cos(w)+dy*np.sin(w)+(g['nx']-1)/2; ly=-dx*np.sin(w)+dy*np.cos(w)+(g['ny']-1)/2; m=min(lx,g['nx']-lx,ly,g['ny']-ly)
        if best is None or m>best[0]: best=(m,i,g['name'],lx,ly)
    m,i,n,lx,ly=best; print(e,h['OBJECT'],h['FILTER01'],'%.0fs'%sh,'mid',Time(jm,format='jd').isot[:23],'shutter end-start %.2f s'%((je-j0)*86400),'air',h['AIRMASS'],'INST-PA',h['INST-PA'],'moon',h['MOON-ILL'],h['MOON-EL'],h['MOON-SEP']); print('   pred %.6f %+.6f sE %.3f sN %.3f r=%.3f deg; fp %.0f %.0f; best CCD det %d name %s suffix %s local %.0f %.0f edge %.0f px = %.0f"'%(ra,de,c[0,0]**.5,c[1,1]**.5,np.hypot(xi,et)*.168/3600,X,Y,i,n,det2suf.get(i),lx,ly,m,m*.17))
    out.append(dict(exp=e,date=d,mid=Time(jm,format='jd').isot,exptime=sh,ra=ra,dec=de,sE=c[0,0]**.5,sN=c[1,1]**.5,det=i,name=n,suffix=det2suf.get(i),lx=lx,ly=ly,edge_px=m,r_deg=float(np.hypot(xi,et)*.168/3600)))
json.dump(out,open('hsc_places.json','w'),indent=1)

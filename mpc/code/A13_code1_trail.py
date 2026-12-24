"""asteroids again with the star shape drawn out along the known motion (uniform trail), centre fitted"""
import sys; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code'); sys.argv=['x']
from A13_code1 import *
from A13_code1_hz import hz
A=json.load(open(W+'/log/asteroids.json'))
for a in A:
    if a['trail_arcsec']<.4 or 'trail_fit_dra' in a or 'mosaic' not in a['image']: continue
    im=a['image']
    if 'cfht' in im: f,ext=im.rsplit('-',1); f=f'{W}/as/{f}.fits'
    else: ext=1; f=[p for p in (f'{W}/as/{im}.im.fits',f'{W}/img/{im}.im.fits') if os.path.exists(p)][0]
    if a['name']=='1282' or ('74220080' in im and a['name']=='273224'): continue
    I=Img(f,ext); r=hz(a['name'],a['stn'],[I.mid.jd-I.exp/172800,I.mid.jd,I.mid.jd+I.exp/172800]); p=np.array([[float(q[3]),float(q[4])] for q in r]); X,Y=map(float,I.w.all_world2pix(*p[1],0)); I.shape(X,Y); I.blanks(X,Y,120); I.stars(); X,Y=I.inv(*p[1]); e=np.array(I.w.all_world2pix(p[:,0],p[:,1],0)); v=(e[:,2]-e[:,0]); L=np.hypot(*v); R=int(np.ceil(1.6*I.fw+L/2)); i,j=int(round(X)),int(round(Y)); c=I.a[j-R:j+R+1,i-R:i+R+1]; y,x=np.mgrid[-R:R+1,-R:R+1]; t=np.linspace(-.5,.5,int(L*3)+3)
    def lin(q): M=np.stack([np.mean([psf(I.p,x-(X-i)-q[0]-s*v[0],y-(Y-j)-q[1]-s*v[1]) for s in t],0).ravel(),np.ones(c.size)],1); k=np.linalg.lstsq(M,c.ravel(),rcond=None)[0]; return c.ravel()-M@k
    z=least_squares(lambda q:lin(q)/I.prms,[.3,.3],diff_step=1e-2).x; T=I.tie(X+z[0],Y+z[1]); dr,dd=(T['ra']-p[1,0])*np.cos(np.radians(p[1,1]))*3600,(T['dec']-p[1,1])*3600; vr,vd=float(r[1][5]),float(r[1][6]); w=np.hypot(vr,vd); al=(dr*vr+dd*vd)/w; ac=(dr*vd-dd*vr)/w
    a.update(trail_fit_dra=round(float(dr),3),trail_fit_ddec=round(float(dd),3),trail_fit_along=round(float(al),3),trail_fit_across=round(float(ac),3),trail_fit_time_offset_s=round(float(al/w*3600),1)); print(im,a['name'],a['exptime'] if 'exptime' in a else I.exp,'point fit',a['dra'],a['ddec'],'trail fit',a['trail_fit_dra'],a['trail_fit_ddec'],'along',a['trail_fit_along'],'across',a['trail_fit_across'],'s',a['trail_fit_time_offset_s'],'eph',a['horizons_error_ra_dec'],flush=True)
    json.dump(A,open(W+'/log/asteroids.json','w'))

import sys; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code'); sys.argv=['x']
from A13_code1 import *
from A13_code1_hz import hz
G2=None
J=json.load(open(W+'/log/ast_near.json'))
try: out=json.load(open(W+'/log/asteroids.json'))
except Exception: out=[]
done={(a['image'],a['name']) for a in out}
for f in sorted(glob.glob(W+'/as/mosaic*.fits')+glob.glob(W+'/img/mosaic*.im.fits')):
    b=os.path.basename(f); k=re.sub(r'-CCD.*|\.fits','',b); L=J.get(k,[]) if 'cfht' not in b else J.get(re.sub('_.*','',k).replace('2229463','2229465').replace('2229464','2229465'),[])
    if not L: continue
    try: H=fits.open(f)
    except Exception: continue
    for ext in range(1,len(H)):
        w=WCS(H[ext].header); nx,ny=H[ext].header.get('ZNAXIS1',H[ext].header['NAXIS1']),H[ext].header.get('ZNAXIS2',H[ext].header['NAXIS2'])
        c=[x for x in L if (lambda p:30<p[0]<nx-30 and 30<p[1]<ny-30)(w.all_world2pix(x[1],x[2],0))]; I=None
        for x in c:
            im=b.replace('.im.fits','').replace('.fits','')+('-'+H[ext].name if 'cfht' in b else '')
            if (im,str(x[0])) in done: continue
            try:
                if I is None:
                    X,Y=map(float,w.all_world2pix(x[1],x[2],0)); I=Img(f,ext); 
                    if len(I.gx)<30: print(im,'few Gaia stars on hand',len(I.gx)); break
                    I.shape(X,Y); I.blanks(X,Y); I.stars()
                stn='T14' if 'cfht' in b else 'V00' if '90' in b else '695'; r=hz(str(x[0]),stn,[I.mid.jd])[0]; ra,de=float(r[3]),float(r[4]); X,Y=I.inv(ra,de); I.blanks(X,Y,150); g=np.arange(-2,2.01,.5*I.px if I.px>.3 else I.px*1.5); S=max((I.fit(X+u/I.px,Y+v/I.px,free=False),u,v) for u in g for v in g if u*u+v*v<=4); o=I.fit(X+S[1]/I.px,Y+S[2]/I.px,True); T=I.tie(o['x'],o['y']); sn=o['f']/I.sig
                dra,dde=(T['ra']-ra)*np.cos(np.radians(de))*3600,(T['dec']-de)*3600; vr,vd=float(r[5]),float(r[6]); v=np.hypot(vr,vd); err=np.hypot(.6*I.fw*I.px/sn,.02); eph=float(r[9]) if r[9].strip() else 0; along=(dra*vr+dde*vd)/v; s=np.hypot(err,eph); gd=np.hypot(G['ra']-T['ra'],0)
                near=float(np.min(np.hypot((G['ra']-T['ra'])*np.cos(np.radians(de)),G['dec']-T['dec'])*3600))
                a=dict(image=im,name=str(x[0]),stn=stn,utc_mid=Time(I.mid,precision=3).isot+'Z',V=float(r[7]),dra=round(dra,3),ddec=round(dde,3),error_arcsec=round(float(err),3),horizons_error_ra_dec=[eph,float(r[10])],rate_arcsec_h=round(float(v),2),along_track=round(float(along),3),time_offset_s=round(float(along/v*3600),1),time_error_detectable_s=round(float(3*s/v*3600),1),sn=round(float(sn),1),width_ratio=round(o['w'],2),n_gaia=T['n'],nearest_gaia_star_arcsec=round(near,1),trail_arcsec=round(float(v*I.exp/3600),2)); out.append(a); print(a,flush=True); json.dump(out,open(W+'/log/asteroids.json','w'))
            except Exception as ex: print('ERR',im,x[0],repr(ex)[:200],flush=True)
print('DONE')

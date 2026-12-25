"""Second, blind measurement of A11 places in public CFHT MegaCam r frames (own code)."""
import json, warnings, sys
import numpy as np, sep
from multiprocessing import Pool
from astropy.io import fits
from astropy.table import Table
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore')
L=[('1525521p','ccd33','12b'),('2164376p','ccd05','17a'),('2165468p','ccd09','17a'),('2165469p','ccd37','17a'),('2229696p','ccd00','17c')]
P=json.load(open('/tmp/w/cfht/places.json')); D=np.pi/180; BETA=3.; K=4*(2**(1/BETA)-1)
def tan(ra,de,r0,d0):
    a=(np.asarray(ra)-r0)*D; d=np.asarray(de)*D; d0=d0*D
    c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a)
    return np.cos(d)*np.sin(a)/c/D*3600,(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a))/c/D*3600
def untan(x,e,r0,d0):
    x=np.asarray(x)/3600*D; e=np.asarray(e)/3600*D; d0=d0*D; q=np.cos(d0)-e*np.sin(d0)
    a=np.arctan2(x,q); return r0+a/D, np.arctan2((np.sin(d0)+e*np.cos(d0))*np.cos(a),q)/D
def mof(p,X,Y):  # p: A,x,y,a,b,c,bg
    dx=X-p[1]; dy=Y-p[2]; return p[0]*(1+np.maximum(p[3]*dx*dx+p[4]*dy*dy+p[5]*dx*dy,-.9))**-BETA+p[6]
def cut(im,x,y,h):
    i,j=int(round(x)),int(round(y))
    if i<h or j<h or i>=im.shape[1]-h or j>=im.shape[0]-h: return None
    Y,X=np.mgrid[j-h:j+h+1,i-h:i+h+1]; return im[j-h:j+h+1,i-h:i+h+1],X,Y
def fit(im,er,x,y,h,fw,shape=None):
    c=cut(im,x,y,h)
    if c is None: return None
    d,X,Y=c; e=cut(er,x,y,h)[0]; ok=np.isfinite(d)
    if ok.mean()<.97: return None
    A=np.nanmax(d[h-2:h+3,h-2:h+3])
    if shape is None:
        f=lambda p:((mof(p,X,Y)-d)/e)[ok]; p0=[A,x,y,K/fw**2,K/fw**2,0,0]; ex=lambda p:p
    else:
        ex=lambda q:[q[0],q[1],q[2],*shape,q[3]]; f=lambda q:((mof(ex(q),X,Y)-d)/e)[ok]; p0=[A,x,y,0]
    r=least_squares(f,p0,x_scale=[max(abs(A),1),1,1]+([.02]*3 if shape is None else [])+[5]); p=np.array(ex(r.x))
    det=4*p[3]*p[4]-p[5]**2
    fwhm=np.sqrt(K/np.sqrt(det/4)) if det>0 else np.nan
    try: cov=np.linalg.inv(r.jac.T@r.jac)
    except Exception: return None
    return dict(p=p,fw=fwhm,ex=np.sqrt(cov[1,1]),ey=np.sqrt(cov[2,2]),chi2=2*r.cost/ok.sum())
Q=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y],-1)
class F: pass
def psfflux(o,x,y,h=None):
    h=h or int(round(1.6*o.fw)); c=cut(o.im,x,y,h)
    if c is None: return np.nan
    d,X,Y=c; ok=np.isfinite(d)
    if ok.mean()<.9 : return np.nan
    m=mof([1,x,y,*o.shape,0],X,Y)*1.; dd=d[ok]; mm=m[ok]; mm0=mm-mm.mean()
    return (dd*mm0).sum()/(mm0**2).sum()   # amplitude with free local background
def maxsn(o,x,y,r=1/.186):
    g=np.arange(-6,7); v=[psfflux(o,x+a,y+b)/o.sig for a in g for b in g if a*a+b*b<=r*r]
    return float(np.nanmax(v)) if np.isfinite(v).any() else np.nan
def sky2pix(o,ra,de):
    xi,et=tan(ra,de,o.r0,o.d0); c=o.C; M=np.array([[c[1,0],c[2,0]],[c[1,1],c[2,1]]]); b=np.stack([xi,et]).reshape(2,-1); p=np.linalg.solve(M,b-c[0][:,None])
    for _ in range(6): p=p+np.linalg.solve(M,b-(Q(p[0],p[1])@c).T)
    return p[0]*1000+o.x0,p[1]*1000+o.y0
def pix2sky(o,x,y):
    t=Q((np.asarray(x,float)-o.x0)/1000,(np.asarray(y,float)-o.y0)/1000)@o.C; return untan(t[...,0],t[...,1],o.r0,o.d0)
def load(a):
    fid,ext,cat=a; o=F(); o.id=fid; rng=np.random.default_rng(7); h=fits.open(f'/tmp/w/cfht/{fid}.fits')[ext]; H=h.header
    raw=h.data.astype(np.float32); bad=(raw<=0)|(raw>=.95*min(65535,H['SATURATE'])); im=raw.copy(order='C'); 
    bad|=raw<.5*np.median(raw[~bad]); bk=sep.Background(im,mask=bad,bw=64,bh=64); im=im-bk.back(); rms=bk.globalrms
    o.ny,o.nx=im.shape; o.er=np.sqrt(rms**2+np.maximum(im,0)/H['GAIN']); 
    s,seg=sep.extract(np.where(bad,0,im).astype(np.float32),2.0,err=rms,mask=bad,minarea=5,segmentation_map=True); im[bad]=np.nan; o.im=im; o.seg=seg
    s=s[(s['npix']>8)]; sx,sy,fl=s['x'],s['y'],s['flux']; o.s=s
    pl=P[fid]; o.r0,o.d0=pl['ra'],pl['dec']; yr=float(pl['mid'][:4])+(np.datetime64(pl['mid'][:10])-np.datetime64(pl['mid'][:4]+'-01-01')).astype(int)/365.25
    g=Table.read(f'/tmp/w/m/cat/gaia_a11_{cat}.csv',format='ascii.csv',fill_values=[('','nan')]); col=lambda n:np.array(np.ma.filled(np.ma.asarray(g[n]).astype(float),np.nan))
    ra,de,pr,pd,G=[col(n) for n in('ra','dec','pmra','pmdec','phot_g_mean_mag')]; k=np.isfinite(pr)&(col('ra_error')<1.5)&(col('ruwe')<1.4); ra,de,pr,pd,G=[v[k] for v in(ra,de,pr,pd,G)]
    dt=yr-2016.; ra=ra+pr*dt/3.6e6/np.cos(de*D); de=de+pd*dt/3.6e6
    CD=np.array([[H['CD1_1'],H.get('CD1_2',0)],[H.get('CD2_1',0),H['CD2_2']]]); X,E=tan(ra,de,H['CRVAL1'],H['CRVAL2'])
    gx,gy=np.linalg.solve(CD,np.stack([X,E])/3600); gx+=H['CRPIX1']-1; gy+=H['CRPIX2']-1
    b=np.argsort(-fl)[:250]; ing=(gx>-150)&(gx<o.nx+150)&(gy>-150)&(gy<o.ny+150); dx=(sx[b][:,None]-gx[ing]).ravel(); dy=(sy[b][:,None]-gy[ing]).ravel(); w=(abs(dx)<150)&(abs(dy)<150); V=np.stack([dx[w],dy[w]],1); T=cKDTree(V)
    n=np.array([len(q) for q in T.query_ball_point(V,5)]); i=n.argmax(); sh=np.median(V[T.query_ball_point(V[i],5)],0); o.vote=int(n.max()); o.shift=sh.tolist()
    t=cKDTree(np.stack([sx,sy],1)); d,j=t.query(np.stack([gx+sh[0],gy+sh[1]],1)); 
    m=d<8; d2=t.query(np.stack([sx[j],sy[j]],1),k=2)[0][:,1]; m&=d2>12; fw0=np.median(2.355*np.sqrt(s['a'][j[m]]*s['b'][j[m]]))
    R=[]; o.x0,o.y0=0,0
    for a_,q in zip(np.where(m)[0],j[m]):
        f=fit(im,o.er,sx[q],sy[q],int(round(1.6*fw0)),fw0)
        if f and np.isfinite(f['fw']) and .5<f['fw']/fw0<2 and f['p'][0]>15*rms and np.hypot(f['p'][1]-sx[q],f['p'][2]-sy[q])<2: R.append((a_,f))
    ff=np.array([f['fw'] for _,f in R]); mf=np.median(ff); R=[r for r,z in zip(R,ff) if abs(z/mf-1)<.15]
    o.shape=np.median([f['p'][3:6] for _,f in R],0); o.fw=float(np.sqrt(K/np.sqrt(o.shape[0]*o.shape[1]-o.shape[2]**2/4))); o.fwsc=float(np.std([f['fw'] for _,f in R])/o.fw); 
    # refit star positions with the frame PSF (same model as the target)
    A=[];xy=[];ee=[]
    for a_,f in R:
        f2=fit(im,o.er,f['p'][1],f['p'][2],int(round(1.6*o.fw)),o.fw,o.shape)
        if f2: A.append(a_);xy.append(f2['p'][1:3]);ee.append(f2['ex'])
    A=np.array(A);xy=np.array(xy); u=np.stack(tan(ra[A],de[A],o.r0,o.d0),1); ee=np.hypot(np.array(ee)*.186,.012); keep=np.ones(len(A),bool)
    o.x0,o.y0=o.nx/2,o.ny/2; M=Q((xy[:,0]-o.x0)/1000,(xy[:,1]-o.y0)/1000)
    for _ in range(8):
        w=1/ee; o.C=np.linalg.lstsq(M[keep]*w[keep,None],u[keep]*w[keep,None],rcond=None)[0]; r=u-M@o.C; sg=1.4826*np.median(abs(r[keep]),0)
        keep=(abs(r)<3.5*np.maximum(sg,.01)).all(1)
    o.n=int(keep.sum()); o.rms=np.std(r[keep],0); N=np.linalg.inv((M[keep]*w[keep,None]).T@(M[keep]*w[keep,None])); red=((r[keep]*w[keep,None])**2).sum(0)/(o.n-6)
    o.tie=lambda x,y:np.sqrt(np.maximum(red,1)*(lambda q:q@N@q)(Q((x-o.x0)/1000,(y-o.y0)/1000)))
    # blank places near the target
    cx,cy=[float(v[0]) for v in sky2pix(o,o.r0,o.d0)]; o.pred=(cx,cy); hh=int(round(1.6*o.fw)); B=[]
    for _ in range(20000):
        x,y=cx+rng.uniform(-500,500),cy+rng.uniform(-500,500); c=cut(seg,x,y,hh)
        if c is not None and c[0].max()==0 and np.isfinite(cut(im,x,y,hh)[0]).all(): B.append((x,y))
        if len(B)>=300: break
    o.B=B; o.sig=1.; z=np.array([psfflux(o,*b) for b in B]); o.sig=float(np.std(z)); o.sigm=float(1.4826*np.median(abs(z-np.median(z)))); o.H=(H['GAIN'],rms)
    del o.tie; o.N=N;o.red=red; o.rng=rng; return o
def tie(o,x,y): q=Q((x-o.x0)/1000,(y-o.y0)/1000); return np.sqrt(np.maximum(o.red,1)*(q@o.N@q))
def meas(o):
    x,y=o.pred; g=np.arange(-16,17); v={(a,b):psfflux(o,x+a,y+b) for a in g for b in g}; a,b=max(v,key=lambda k:-9e9 if not np.isfinite(v[k]) else v[k]); hh=int(round(1.6*o.fw))
    f=fit(o.im,o.er,x+a,y+b,hh,o.fw,o.shape); fr=fit(o.im,o.er,x+a,y+b,hh,o.fw); p=f['p']; ra,de=pix2sky(o,p[1],p[2]); T=tie(o,p[1],p[2]); xy=[]
    for bx,by in o.B[:120]:
        c=cut(o.im,bx,by,hh); X0,Y0=int(round(bx)),int(round(by)); sx,sy=X0+o.rng.uniform(-.5,.5),Y0+o.rng.uniform(-.5,.5)
        m=mof([p[0],sx,sy,*o.shape,0],c[1],c[2]); im=c[0]+o.rng.poisson(m*o.H[0])/o.H[0]; q=fit(im,np.sqrt(o.H[1]**2+m/o.H[0]),hh,hh,hh,o.fw,o.shape)
        if q: xy.append((q['p'][1]+X0-hh-sx,q['p'][2]+Y0-hh-sy))
    xy=np.array(xy); e=xy.std(0)*.186; ro=o.im.copy(); Y,X=np.mgrid[0:o.ny,0:o.nx]; ro=o.im-mof([*p[:6],0],X,Y); o2=F(); o2.__dict__.update(o.__dict__); o2.im=ro
    R=1.5*o.fw; k=np.arange(-int(R),int(R)+1); S=[(psfflux(o2,p[1]+i,p[2]+j)/o.sig,i,j) for i in k for j in k if i*i+j*j<=R*R]; mx=max(S)
    d=np.sort(np.hypot(o.s['x']-p[1],o.s['y']-p[2])); xi,et=tan(ra,de,o.r0,o.d0)
    return dict(id=o.id,ra=round(float(ra),7),dec=round(float(de),7),err_ra_cosdec_arcsec=round(float(np.hypot(e[0],T[0])),4),err_dec_arcsec=round(float(np.hypot(e[1],T[1])),4),planted_err_arcsec=e.round(4).tolist(),planted_bias_arcsec=(xy.mean(0)*.186).round(4).tolist(),n_planted=len(xy),tie_err_arcsec=T.round(4).tolist(),off_from_place_arcsec=[round(float(xi),3),round(float(et),3)],x=round(float(p[1]),3),y=round(float(p[2]),3),n_gaia=o.n,gaia_rms_arcsec=o.rms.round(4).tolist(),shift_px=o.shift,votes=o.vote,sn=round(float(psfflux(o,p[1],p[2])/o.sig),1),n_blank=len(o.B),blank_std_over_mad=round(o.sig/o.sigm,2),fwhm_star_arcsec=round(o.fw*.186,3),width_ratio=round(float(fr['fw']/o.fw),3),star_width_scatter=round(o.fwsc,3),chi2=round(float(f['chi2']),2),second_source_max_resid_sn=round(float(mx[0]),1),second_source_offset_px=[int(mx[1]),int(mx[2])],next_detection_arcsec=round(float(d[d>2][0]*.186),2),scale_arcsec_px=round(float(np.hypot(*o.C[1])/1000),5))
def cross(o,ra,de):
    x,y=[float(v[0]) for v in sky2pix(o,ra,de)]; inn=20<x<o.nx-20 and 20<y<o.ny-20
    return dict(covered=inn,**({'max_sn_1arcsec':round(maxsn(o,x,y),1),'blank_max_sn_median_95pct':np.nanpercentile([maxsn(o,*b) for b in o.B[:100]],[50,95]).round(1).tolist()} if inn else {}))
def chance(z):
    a,b=z; m=24; S=a.s; k=(S['x']>m)&(S['x']<a.nx-m)&(S['y']>m)&(S['y']<a.ny-m); S=S[k]; ra,de=pix2sky(a,S['x'],S['y']); u,v=sky2pix(b,ra,de); k=(u>m)&(u<b.nx-m)&(v>m)&(v<b.ny-m); n=0; miss=[]; un=0
    for x,y,uu,vv,rr,dd in zip(S['x'][k],S['y'][k],u[k],v[k],ra[k],de[k]):
        if not psfflux(a,x,y)/a.sig>20: continue
        f=fit(a.im,a.er,x,y,int(round(1.6*a.fw)),a.fw)
        if not f or not .8<f['fw']/a.fw<1.25: continue
        n+=1; q=maxsn(b,uu,vv)
        if not np.isfinite(q): un+=1
        elif q<5: miss.append([round(float(rr),6),round(float(dd),6),round(float(psfflux(a,f['p'][1],f['p'][2])/a.sig),1),round(q,1),round(float(f['fw']/a.fw),2),round(float(f['chi2']),1)])
    Y,X=np.mgrid[m:a.ny-m:10,m:a.nx-m:10]; r,d=pix2sky(a,X.ravel(),Y.ravel()); u,v=sky2pix(b,r,d); ar=((u>m)&(u<b.nx-m)&(v>m)&(v<b.ny-m)).sum()*100*(.186/60)**2
    return dict(present_in=a.id,absent_in=b.id,area_arcmin2=round(float(ar),2),starlike_sn20=n,unmeasurable_in_other=un,absent=len(miss),list_ra_dec_sn_othersn_widthratio_chi2=miss)
if __name__=='__main__':
    OUT='/home/user/tess-moving-objects/link/work/code2_A11_cfht.json'
    with Pool(4) as p:
        O=p.map(load,L,chunksize=1); R=p.map(meas,O,chunksize=1); res=dict(status='blind second measurement; not a confirmation by itself',frames=R)
        for r in R: print(r)
        o={q.id:q for q in O}; r={q['id']:q for q in R}; pr=[('2164376p','2165468p'),('2164376p','2165469p'),('2165468p','2164376p'),('2165469p','2164376p')]
        cr=p.starmap(cross,[(o[b],r[a]['ra'],r[a]['dec']) for a,b in pr]); res['same_place_other_frame']=[dict(place_of=a,frame=b,**c) for (a,b),c in zip(pr,cr)]; print(res['same_place_other_frame'],flush=True)
        json.dump(res,open(OUT,'w'),indent=1)
        res['chance']=p.map(chance,[(o['2165468p'],o['2164376p']),(o['2164376p'],o['2165468p'])],chunksize=1); print(res['chance'])
        json.dump(res,open(OUT,'w'),indent=1)

#!/usr/bin/env python
"""Exposure-time check of DECam frames with numbered asteroids.
python timecheck.py EXPNUM ...   (needs exp.json from q1.py, id/ from ident.py, pk/ from pick.py)
Writes m/<expnum>.json with one row per asteroid."""
import sys,os,json,time,io,requests,numpy as np,warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
from scipy.optimize import least_squares
from scipy.special import erf
import sep; sep.set_extract_pixstack(3000000)
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from tc_dl import dl
E=json.load(open(D+'/exp.json')); R3=180/np.pi*3600
ss=requests.Session(); ss.headers['User-Agent']='astro-research-client/1.0'
os.makedirs(D+'/g',exist_ok=True); os.makedirs(D+'/m2',exist_ok=True)
def gaia(c,ra,de):
  fn=f'{D}/g/{c}.csv'
  if not os.path.exists(fn):
    q=f"SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},0.18)) AND phot_g_mean_mag<20.6 AND pmra IS NOT NULL"
    t=''
    for k in range(5):
      try:
        r=ss.get('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=60)
        if r.status_code==200 and r.text.startswith('source_id'): t=r.text; break
      except Exception as e: pass
      time.sleep(4*(k+1))
    if not t: raise RuntimeError('gaia')
    open(fn+'.p','w').write(t); os.rename(fn+'.p',fn)
  return np.genfromtxt(fn,delimiter=',',names=True)
def tp(ra,de,ra0,de0):
  a=np.radians(np.asarray(ra)-ra0); d=np.radians(de); d0=np.radians(de0)
  c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a)
  return np.cos(d)*np.sin(a)/c*R3,(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a))/c*R3
def moff(p,X,Y,b,tr=None):
  # elliptical Moffat; shape b=(sxx,syy,sxy,beta); tr=(tx,ty) trail vector in pixels
  f,x0,y0,s=p; M=0
  ts=[(0,0)] if tr is None else [(u*tr[0],u*tr[1]) for u in (np.arange(11)-5)/11.]
  for u,v in ts:
    dx=X-x0-u; dy=Y-y0-v
    M=M+(1+b[0]*dx*dx+b[1]*dy*dy+2*b[2]*dx*dy)**-b[3]
  return f*M/len(ts)+s
H=9
def cut(im,x,y,h=None):
  h=h or H
  i,j=int(round(x)),int(round(y))
  if i-h<0 or j-h<0 or i+h+1>im.shape[1] or j+h+1>im.shape[0]: return None
  Y,X=np.mgrid[j-h:j+h+1,i-h:i+h+1]; return im[j-h:j+h+1,i-h:i+h+1].astype(float),X.astype(float),Y.astype(float)
def fitpos(im,x,y,b,rms,g,sky,tr=None):
  c=cut(im,x,y)
  if c is None: return None
  d,X,Y=c
  if not np.isfinite(d).all(): return None
  w=1/np.sqrt(rms**2+np.clip(d,0,None)/g); p0=[max(d.max(),rms),x,y,0]
  for it in range(2):
    fun=lambda p:((moff(p,X,Y,b,tr)-d)*w).ravel()
    r=least_squares(fun,p0,x_scale=[abs(p0[0])+rms,.1,.1,rms],loss='soft_l1',f_scale=4); p0=r.x
  C=np.linalg.pinv(r.jac.T@r.jac); chi=np.sum(fun(r.x)**2)/(d.size-4)
  return r.x,np.sqrt(np.abs(np.diag(C))),chi,d.max()
def tie(S,q,rad=None):
  """Predict tangent-plane place at q=(x,y): WCS place + polynomial (cubic when enough stars) + colour term.
  S: x y xi eta col sig wxi weta (WCS tangent place). q: x y wxi weta"""
  n=len(S); deg=3 if n>=45 else 2 if n>=25 else 1
  pw=[(i,j) for i in range(deg+1) for j in range(deg+1-i)]
  B=lambda x,y:np.stack([(x/1000-1)**i*(y/2000-1)**j for i,j in pw],-1)
  A=np.c_[B(S[:,0],S[:,1]),S[:,4]-0.9]; Y=S[:,2:4]-S[:,6:8]; a=np.r_[B(q[0],q[1]),0.]
  w=1/(S[:,5]**2+0.008**2); keep=np.ones(n,bool); pr=np.zeros(len(a)); pr[-1]=1/0.02**2
  for it in range(5):
    W=w*keep; N=A.T@(A*W[:,None])+np.diag(pr); c=np.linalg.solve(N,A.T@(Y*W[:,None]))
    res=Y-A@c; rr=np.hypot(*res.T); sc=max(1.,1.4826*np.median(rr*np.sqrt(w))/1.75); keep=rr*np.sqrt(w)<3.5*sc
  return a@c+q[2:4],float((a@np.linalg.inv(N)@a)**.5*sc),int(keep.sum()),res,keep
def chip(n,layer,c,objs):
  global H
  H=16 if n=='970178' else 9
  fn=dl(layer,c)
  if fn is None: return [dict(name=o['name'],chip=c,fail='no image') for o in objs]
  h=fits.open(fn); hd=h[-1].header; im=h[-1].data.astype('f4'); h.close(); e=E[n]
  w=WCS(hd); ny,nx=im.shape; ra0,de0=[float(v) for v in w.all_pix2world(nx/2,ny/2,0)]
  bad=~np.isfinite(im); im[bad]=0
  bk=sep.Background(im.copy(order='C'),mask=bad,bw=128,bh=128); im=im-bk.back(); rms=bk.globalrms; g=np.mean([hd.get('GAINA',4),hd.get('GAINB',4)])
  if g<1.5: g=4.
  sat=0.6*hd.get('SATURATE',40000)
  G=gaia(c,ra0,de0); ep=Time(e['mjd'],format='mjd'); dt=(ep.jyear-2016.0)
  G=G[(G['ruwe']<1.4)&np.isfinite(G['bp_rp'])&(G['phot_g_mean_mag']>15)]
  P=get_body_barycentric('earth',ep).xyz.to_value('au'); a,d=np.radians(G['ra']),np.radians(G['dec']); px=np.nan_to_num(G['parallax'])
  fa=P[0]*np.sin(a)-P[1]*np.cos(a); fd=P[0]*np.cos(a)*np.sin(d)+P[1]*np.sin(a)*np.sin(d)-P[2]*np.cos(d)
  de=G['dec']+(G['pmdec']*dt+px*fd)/3.6e6; ra=G['ra']+(G['pmra']*dt+px*fa)/3.6e6/np.cos(d)
  x,y=w.all_world2pix(ra,de,0); ok=(x>15)&(x<nx-15)&(y>15)&(y<ny-15); G,ra,de,x,y=G[ok],ra[ok],de[ok],x[ok],y[ok]
  # rough shift from sep detections
  o=sep.extract(im.copy(order='C'),8*rms,mask=bad); m=o['peak']<sat; ox,oy=o['x'][m],o['y'][m]
  dX=(ox[:,None]-x)[(abs(ox[:,None]-x)<25)&(abs(oy[:,None]-y)<25)]; dY=(oy[:,None]-y)[(abs(ox[:,None]-x)<25)&(abs(oy[:,None]-y)<25)]
  cnt=[(np.hypot(dX-u,dY-v)<2).sum() for u,v in zip(dX,dY)]; k=int(np.argmax(cnt)); s_=np.hypot(dX-dX[k],dY-dY[k])<2; sx,sy=np.median(dX[s_]),np.median(dY[s_])
  # PSF shape from bright isolated stars
  sh=[]; pk_=[]
  br=np.argsort(G['phot_g_mean_mag'])
  for i in br:
    ct=cut(im,x[i]+sx,y[i]+sy)
    if ct is None or ct[0].max()>0.7*sat or ct[0].max()<40*rms: continue
    if (np.hypot(ox-x[i]-sx,oy-y[i]-sy)<14).sum()!=1: continue
    dd,X,Y=ct; ww=1/np.sqrt(rms**2+np.clip(dd,0,None)/g+(0.02*dd)**2)
    r=least_squares(lambda p:((moff(p[:4],X,Y,p[4:])-dd)*ww).ravel(),[dd.max(),x[i]+sx,y[i]+sy,0,.08,.08,0,2.8],x_scale=[dd.max(),.1,.1,rms,.02,.02,.02,1],bounds=([0,-1e5,-1e5,-1e9,.001,.001,-1,1.3],[1e9,1e5,1e5,1e9,2,2,1,9]))
    sh.append(r.x[4:]); pk_.append(dd.max())
    if len(sh)>=70: break
    if len(sh)==40:
      q=np.array(sh); q=2*np.sqrt((2**(1/q[:,3])-1)/np.sqrt(np.clip(q[:,0]*q[:,1]-q[:,2]**2,1e-6,None))); q=q[q>1.5]
      if len(q) and (q<1.15*np.sort(q)[2 if len(q)>2 else 0]).sum()>=20: break
  if len(sh)<3: return [dict(name=o['name'],chip=c,fail='no psf stars') for o in objs]
  sh=np.array(sh); fs=2*np.sqrt((2**(1/sh[:,3])-1)/np.sqrt(np.clip(sh[:,0]*sh[:,1]-sh[:,2]**2,1e-6,None))); f0=np.sort(fs[fs>1.5])[max(2,int(.05*(fs>1.5).sum()))]; kk=(fs>1.5)&(fs<1.15*f0); sat=min(sat,1.1*np.array(pk_)[kk].max()) if (fs>1.4*f0).sum()>=5 else sat; sh=sh[kk]
  b=np.median(sh,0); fw=2*np.sqrt((2**(1/b[3])-1)/np.sqrt(b[0]*b[1]-b[2]**2))
  wt=lambda X,Y:[float(v) for v in tp(*w.all_pix2world(X,Y,0),ra0,de0)]
  xi,eta=tp(ra,de,ra0,de0); T=[]; sid=[]
  for i in br:
    if len(T)>=120: break
    if (np.hypot(ox-x[i]-sx,oy-y[i]-sy)<12).sum()>1: continue
    f=fitpos(im,x[i]+sx,y[i]+sy,b,rms,g,0)
    if f is None: continue
    p,er,chi,mx=f
    if mx>sat or p[0]<8*rms or np.hypot(p[1]-x[i]-sx,p[2]-y[i]-sy)>1.5: continue
    sg=np.hypot(np.hypot(er[1],er[2])/1.414*.263,0.0) ; T.append([p[1],p[2],xi[i],eta[i],G['bp_rp'][i],sg,*wt(p[1],p[2])]); sid.append(p[0]/rms)
  T=np.array(T); sid=np.array(sid)
  if len(T)<15: return [dict(name=o['name'],chip=c,fail=f'only {len(T)} stars') for o in objs]
  dq=T[:,2:4]-T[:,6:8]; k=np.hypot(*(dq-np.median(dq,0)).T)<0.5; T=T[k]; sid=sid[k]
  # leave-one-out errors: residual of each star predicted by the others
  loo=[]
  for i in range(len(T)):
    c0,s0,n0,_,_=tie(np.delete(T,i,0),T[i,[0,1,6,7]]); 
    # colour of star i removed with its own local slope
    loo.append([*(T[i,2:4]-c0),T[i,5],T[i,4],n0])
  loo=np.array(loo); np.save(f"{D}/g/{c}.npy",np.c_[loo,T[:,:5],sid])
  loo=np.array(loo); bright=(loo[:,2]<0.008)&(abs(loo[:,3]-0.95)<0.45)
  if bright.sum()<8: bright=loo[:,2]<np.sort(loo[:,2])[min(12,len(loo)-1)]
  v=1.4826*np.median(np.abs(loo[bright,:2]),0); atm=float(np.sqrt(max(np.mean(v**2)-np.mean(loo[bright,2]**2),0.004**2)))
  out=[]
  for ob in objs:
    X0,Y0=w.all_world2pix(ob['ra'],ob['dec'],0); X0=float(X0)+sx; Y0=float(Y0)+sy
    ex=e['ex']; X1,Y1=w.all_world2pix(ob['ra']+ob['rra']*ex/1.296e7/np.cos(np.radians(ob['dec'])),ob['dec']+ob['rde']*ex/1.296e7,0); tr=(float(X1)+sx-X0,float(Y1)+sy-Y0)
    f=fitpos(im,X0,Y0,b,rms,g,0,tr); r=dict(name=ob['name'],V=ob['V'],chip=c)
    if f is None: r['fail']=f'edge {X0:.0f} {Y0:.0f}'; out.append(r); continue
    p,er,chi,mx=f; sn=p[0]/er[0]
    near=[float(q) for q in np.sort(np.hypot(ox-p[1],oy-p[2]))[:2]]
    nst=np.hypot(x+sx-p[1],y+sy-p[2]).min() if len(x) else 99
    c0,s0,nl,_,_=tie(T,[p[1],p[2],*wt(p[1],p[2])]); a_xi,a_eta=tp(ob['ra'],ob['dec'],ra0,de0); off=c0-np.array([a_xi,a_eta])
    # motion direction on the tangent plane
    q1=tp(ob['ra']+ob['rra']/3600/np.cos(np.radians(ob['dec'])),ob['dec']+ob['rde']/3600,ra0,de0); u=np.array([q1[0]-a_xi,q1[1]-a_eta]); rate=np.hypot(*u); u/=rate
    al=off@u; cr=off@np.array([-u[1],u[0]])
    ph=np.hypot(er[1],er[2])/1.414*.263; orb=np.hypot(ob['s3ra'] or 0,ob['s3de'] or 0)/1.414/3; sg=float(np.sqrt(ph**2+s0**2+atm**2+orb**2))
    flag=[]
    if np.hypot(*off)>max(0.15,5*sg): flag.append('off>0.15')
    if mx>sat: flag.append('sat')
    if chi>3: flag.append('chi')
    if len(near)>1 and near[1]<9: flag.append('neighbour')
    if nst<9: flag.append('star')
    if sn<8: flag.append('faint')
    if bad[max(0,int(p[2])-6):int(p[2])+7,max(0,int(p[1])-6):int(p[1])+7].any(): flag.append('badpix')
    r.update(ra=ob['ra'],dec=ob['dec'],x=round(float(p[1]),2),y=round(float(p[2]),2),d_along=round(float(al),4),d_across=round(float(cr),4),rate_arcsec_per_h=round(float(rate),2),dt_s=round(float(al/rate*3600),2),dt_err_s=round(float(sg/rate*3600),2),sn=round(float(sn),1),chi=round(float(chi),2),ph=round(float(ph),4),tie=round(float(s0),4),atm=round(atm,4),orb1s=round(float(orb),4),nstars=len(T),nlocal=nl,fwhm_pix=round(float(fw),2),flag=flag)
    out.append(r)
  return out
def pre(l,c):
  try:
    fn=dl(l,c); h=fits.open(fn); w=WCS(h[-1].header); ny,nx=h[-1].shape; gaia(c,*[float(v) for v in w.all_pix2world(nx/2,ny/2,0)])
  except Exception as ex: print('pre',c,repr(ex)[:80],flush=True)
def good(n):
  pk=[o for o in json.load(open(f'{D}/pk2/{n}.json')) if o['chips']]; g=[o for o in pk if max(o['s3ra'],o['s3de'])<0.05]
  return (g if len(g)>=3 else pk)[:int(os.environ.get('CAP',4))]
def main(n):
  pk=good(n); by={}
  for o in pk:
    if o['chips']: by.setdefault(tuple(o['chips']),[]).append(o)
  out=[]
  for (l,c),obs in by.items():
    fo=f'{D}/m2/{c}.json'
    if os.path.exists(fo): r=json.load(open(fo))
    else:
      try: r=chip(n,l,c,obs)
      except Exception as ex: r=[dict(name=o['name'],chip=c,fail=repr(ex)[:100]) for o in obs]
      json.dump(r,open(fo,'w'),default=float)
    out+=r
    for o in r: print(n,o['chip'],o['name'][:22],{k:o.get(k) for k in ('V','sn','dt_s','dt_err_s','d_along','d_across','ph','tie','atm','orb1s','nstars','nlocal','chi','fwhm_pix','flag','fail') if o.get(k) is not None},flush=True)
  return out
if __name__=='__main__':
  ns=sys.argv[1:]
  P=[]
  for n in ns:
    p=f'{D}/pk2/{n}.json'
    if os.path.exists(p): P+=[tuple(o['chips']) for o in good(n)]
  ex=ThreadPoolExecutor(2); fut=[ex.submit(pre,*c) for c in dict.fromkeys(P)]
  for n in ns:
    if os.path.exists(f'{D}/pk2/{n}.json'): main(n)

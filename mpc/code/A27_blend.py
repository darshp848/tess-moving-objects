"""fit the object together with catalog sources inside 3 arcsec (star shape, place fixed at the catalog, flux free)"""
import measure as M,json,numpy as np
from astropy.io import fits
out={}
for n,ch,ra,de in M.P0:
  o=json.load(open(f'out/{n}.json')); c=np.cos(np.radians(o['dec'])); t=fits.getdata(f'aux/ls_{M.night(n)}.fits'); d=np.hypot((t['ra']-o['ra'])*c,t['dec']-o['dec'])*3600; I=np.where(d<3.2)[0]
  if not len(I): continue
  s=M.Chip(M.path(ch),ch); s.stars(M.HERE+f'aux/gaia_{ch}.csv',o['x'],o['y']); X,Y=o['x'],o['y']
  J=np.array([[(s.w.all_pix2world([X+a],[Y+q],0)[i][0]-s.w.all_pix2world([X],[Y],0)[i][0])*(c if i==0 else 1)*3600 for a,q in((1,0),(0,1))] for i in(0,1)]); Ji=np.linalg.inv(J)
  nb=[Ji@[(t['ra'][i]-o['ra'])*c*3600,(t['dec'][i]-o['dec'])*3600] for i in I]
  z,xx,yy,ok=s.box(X,Y,13); cx,cy=X,Y; m=lambda u,v:M.moff([1,u,v,0,*s.shape],xx,yy,s.beta)
  cols=[m(X+a,Y+b)[ok] for a,b in nb]
  for _ in range(15):
    A=np.c_[m(cx,cy)[ok],np.ones(ok.sum()),*cols]; F=np.linalg.lstsq(A,z[ok],rcond=None)[0][0]; mx=(m(cx+.02,cy)-m(cx-.02,cy))[ok]/.04; my=(m(cx,cy+.02)-m(cx,cy-.02))[ok]/.04
    k=np.linalg.lstsq(np.c_[A,F*mx,F*my],z[ok],rcond=None)[0]; cx+=k[-2]; cy+=k[-1]
  q=s.fitfix(X,Y,13); sh=J@[cx-X,cy-Y]; s0=J@[q[1]-X,q[2]-Y]; nf=o['flux']/o['sn']
  out[n]=dict(shift=[float(v) for v in sh],flux_ratio=[float(v/k[0]) for v in k[2:-2]],err_ratio=float(nf/k[0]),obj_flux_change=float(k[0]/o['flux']),sep=[float(d[i]) for i in I]); print(n,'shift E,N of joint fit %.3f %.3f'%tuple(sh),'box13 alone %.3f %.3f'%tuple(s0),'flux ratios',np.round(k[2:-2]/k[0],3),'+-%.3f'%(nf/k[0]),'F/F0 %.3f'%(k[0]/o['flux']),'sep',d[I].round(2),flush=True)
json.dump(out,open('out/blend.js','w'),indent=1)
# fixed source near the 2016 place, from other nights
E=json.load(open('aux/exposures.json'))['161002']; t=fits.getdata('aux/ls_161002.fits'); r0,d0=13.70456,-15.46195; i=np.argmin(np.hypot((t['ra']-r0)*.964,t['dec']-d0)); R,D=float(t['ra'][i]),float(t['dec'][i]); print('source',R,D)
S={}
for im,(y,ch,b) in sorted(E.items()):
  p=M.path(ch)
  if not p or im[4:10]=='161002': continue
  s=M.Chip(p,ch); x,y=[float(v[0]) for v in s.px(R,D)]
  if not(15<x<s.nx-15 and 15<y<s.ny-15): print(im,b,'off'); continue
  s.stars('aux/gaia_decam-579897-S25.csv',x,y); q=s.tie(x,y,x,y); X,Y=[float(v[0]) for v in s.px(R-q['d0'][0]/3600/.964,D-q['d0'][1]/3600)]; nf=s.noise(s.blanks(X,Y,200)); z=s.zp('aux/ps_161002.csv'); f=s.flux(X,Y)
  if z: g=10**(-.4*(z[0]-25)); S.setdefault(b,[]).append((f*g,nf*g)); print(im,b,'S/N at source %.1f'%(f/nf),'lim5 %.2f'%(z[0]-2.5*np.log10(5*nf)),flush=True)
for b,v in S.items():
  v=np.array(v); w=v[:,1]**-2; f=(v[:,0]*w).sum()/w.sum(); e=w.sum()**-.5; o={'g':'044353','r':'043951','i':'044153'}.get(b); fo=10**(-.4*(json.load(open(f'out/c4d_161002_{o}.json'))['mag']-25)) if o else np.nan; print(b,'flux %.3f +- %.3f'%(f,e),'mag %.2f'%(25-2.5*np.log10(max(f,1e-3))),'ratio to object %.3f +- %.3f (limit 0.100)'%(f/fo,e/fo))

from survey import *
from scipy.interpolate import CubicSpline
import csv
def extract(q,xy,rad=10):
 # Stamp centered on the path predicted by the discovery data alone.
 n=len(q)
 X,Y=np.rint(xy).astype(int).T
 o=np.arange(-rad,rad+1)
 x=X[:,None,None]+o[None,None,:];y=Y[:,None,None]+o[None,:,None]
 a=q[np.arange(n)[:,None,None],np.clip(y,0,2047),np.clip(x,0,2047)].astype('f')/20
 good=(a>-6)&(x>=0)&(x<2048)&(y>=0)&(y<2048)
 stamp=np.where(good,a,0).sum(axis=0)/np.sqrt(good.sum(axis=0).clip(1))
 stamp[good.sum(axis=0)<.65*n]=np.nan
 return stamp,a[:,rad,rad],good[:,rad,rad]
def metrics(q,xy):
 s,a,good=extract(q,xy)
 Y,X=np.mgrid[-10:11,-10:11]
 outside=s[(X**2+Y**2>=16)&np.isfinite(s)]
 if len(outside)<70 or good.sum()<.7*len(q):return 0.,0.,0.
 med=np.median(outside)
 sd=max(.65,float(np.median(abs(outside-med))*1.4826))
 value=(s[10,10]-med)/sd
 seg=np.array([a[u].sum()/np.sqrt(max(1,len(u)))/sd for u in np.array_split(np.where(good)[0],6)])
 diff=(s[10,10]-np.nanmedian(s[(X**2+Y**2>=6)&(X**2+Y**2<=14)]))/sd
 return float(value),int((seg>0).sum()),float(diff)
def vet(sec):
 dest,t,w,q=setup(sec)
 _,tt,_,qq=setup(str(sec)+'_h')
 assert not set(tt).intersection(t)
 out=[];tiles=sorted(dest.glob('tile*.json'))
 assert len(tiles)==64
 for p in tiles:
  j=json.loads(p.read_text())
  v,d=geo(w,j['x'],j['y'],t)
  for sign,mode in [(1,'pro'),(-1,'anti')]:
   for r in j[mode]['hits']:
    if not r['passes']:continue
    xy=np.array([r['x'],r['y']])+d[r['idx']]*sign
    hxy=CubicSpline(t,xy)(tt)
    dz,ds,dc=metrics(q,xy)
    hz,hs,hc=metrics(qq,hxy)
    mk=False
    if sec==23:
     mk=bool(np.linalg.norm(np.array([r['x']-1011,r['y']-229]))<12)
    out.append(dict(mode=mode,x=r['x'],y=r['y'],ra=r['sky'][0],dec=r['sky'][1],vx=r['v'][0],vy=r['v'][1],idx=r['idx'],score=r['score'],local=dz,contrast=dc,hold=hz,hsegments=hs,hcontrast=hc,near_Makemake=mk,repeat=bool(dz>=6 and dc>=4 and hz>=5 and hs>=5 and hc>=4)))
 with (dest/'repeat.csv').open('w',newline='') as f:
  wr=csv.DictWriter(f,fieldnames=out[0].keys());wr.writeheader();wr.writerows(out)
 for m in ['pro','anti']:
  a=[r for r in out if r['mode']==m];print(sec,m,len(a),sum(r['repeat'] for r in a),flush=True)
  for r in sorted(a,key=lambda r:-r['hold'])[:4]:print(r['x'],r['y'],np.round([r[k] for k in ['score','local','hold','hsegments','hcontrast']],2),flush=True)
if __name__=='__main__':vet(int(sys.argv[1]))


"""Mean offset of each ZTF season from an orbit, as one place per season. winpos.py ORBIT.json WORK OUT.json TAG [TAG ...]"""
from lib import *
x,c,ep=load(sys.argv[1]); W=sys.argv[2]; g=np.arange(-2.5,2.51,.1); GX,GY=np.meshgrid(g,g); out=[]
for t in sys.argv[4:]:
    w=np.load(f'{W}/win_{t}.npz'); r,d=sky(x[None],ep,w['t'],'ztf',8.); E,N=off(r,d,w['ra'][:,None],w['de'][:,None]); u_,v=read(w['psi'],w['phi'],E+GX.ravel()[None],N+GY.ravel()[None]); Z=sn(u_,v).reshape(GX.shape); k=np.unravel_index(Z.argmax(),Z.shape); wt=read(w['psi'],w['phi'],E,N)[1][:,0]; tm=float((wt*w['t']).sum()/wt.sum()); s=float(Z.max()); e=float(np.hypot(1.1/s,.1)); a,b=sky(x[None],ep,[tm],'ztf',8.); de=b[0,0]+g[k[0]]/3600; ra=a[0,0]+g[k[1]]/3600/np.cos(np.radians(de)); out.append(dict(tag=t,mjd=tm,site='ztf',ra=ra,dec=de,err=round(e,3),sn=round(s,1),images=len(w['t']))); print(t,Time(tm,format='mjd').iso[:10],'images',len(w['t']),'S/N at the orbit %.1f, best %.1f'%(Z[25,25],s),'offset E %.1f N %.1f'%(g[k[1]],g[k[0]]),'+- %.2f'%e)
json.dump(out,open(sys.argv[3],'w'),indent=1)

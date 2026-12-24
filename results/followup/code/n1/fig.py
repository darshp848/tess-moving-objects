"""Picture for n1.md. fig.py WORK"""
from lib import *; import glob
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
W=sys.argv[1]; x,c,ep=load(R+'n1_orbit4.json'); P=pickle.load(open(W+'/c2.pkl','rb')); G=np.arange(-125.,125.1,.2); g=np.arange(-20,20.5,1.); GX,GY=np.meshgrid(g,g)
f,a=plt.subplots(2,4,figsize=(15,7.8)); a=a.ravel(); T=[('Z6b','ZTF 2018/19'),('Z4a','ZTF Aug-Dec 2019'),('Z4b','ZTF Feb-May 2020'),('Z6a','ZTF 2020/21')]; sums=[]
for q,(t,n) in zip(a,T):
    w=np.load(f'{W}/win_{t}.npz'); r,d=sky(x[None],ep,w['t'],'ztf',8.); E,N=off(r,d,w['ra'][:,None],w['de'][:,None]); u_,v=read(w['psi'],w['phi'],E+GX.ravel()[None],N+GY.ravel()[None]); Z=sn(u_,v).reshape(GX.shape); q.imshow(Z,origin='lower',extent=(-20.5,20.5,-20.5,20.5),vmin=-3,vmax=10,cmap='gray'); q.set_xlim(20,-20); q.set_title(f'{n}: {len(w["t"])} images, S/N {Z[20,20]:.1f}',fontsize=10)
for q,n,k,t in ((a[4],13,'S','CFHT r 13 Dec 2009'),(a[5],13,'O','same sky place, 14 Dec'),(a[6],14,'S','CFHT r 14 Dec 2009'),(a[7],14,'O','same sky place, 13 Dec')):
    M=P[n][k]; b=(abs(G-21)<12); q.imshow(M[np.ix_(abs(G-21.7)<12,b)],origin='lower',extent=(-12,12,-12,12),vmin=-3,vmax=15,cmap='gray'); q.set_xlim(12,-12); q.set_title(t,fontsize=10); q.plot([2.5,4.5],[0,0],'r'); q.plot([-2.5,-4.5],[0,0],'r')
for q in a: q.set_xlabel('arcsec, east left',fontsize=8)
f.suptitle('N1: ZTF difference images stacked along one orbit (top); S/N maps of five CFHT r frames per night (bottom)',fontsize=11); f.tight_layout(); f.savefig(R+'n1.png',dpi=70)

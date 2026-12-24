from pk import *; from scipy.ndimage import convolve
ra,de=14.573548,-16.584294; l=[x for x in lst2(ra,de) if x['image']=='c4d_180901_090610'][0]; G,w,a,bd,sd=smap(l,True); c=np.cos(np.radians(de)); x,y=map(float,w.all_world2pix(ra,de,0)); print('x y',x,y,a.shape,'on good pixels',not bd[int(y),int(x)])
cr,cd=map(float,w.all_pix2world(a.shape[1]/2,a.shape[0]/2,0)); cal=calib(G,w,a,'z',cr,cd); r=1.6/.262; yy,xx=np.mgrid[-7:8,-7:8]; k=(xx**2+yy**2<=r*r).astype('f4'); S=convolve(a,k,mode='constant')
def best(X,Y): 
    q=S[Y-6:Y+7,X-6:X+7]; yy,xx=np.mgrid[-6:7,-6:7]; m=yy**2+xx**2<=(1.5/.262)**2; return q[m].max()
K_=cat(cr,cd); X,Y=int(round(x)),int(round(y)); v=best(X,Y); rng=np.random.default_rng(0); R=[]
KX,KY=w.all_world2pix(K_['ra'],K_['dec'],0); br=K_['flux_z']>.6
near=np.hypot(KX-x,KY-y).min()*.262; print('nearest catalog source',round(near,1),'arcsec')
while len(R)<200:
    p,q=rng.integers(60,a.shape[1]-60),rng.integers(60,a.shape[0]-60)
    if bd[q-10:q+11,p-10:p+11].any() or np.hypot(KX[br]-p,KY[br]-q).min()<4/.262: continue
    R.append(best(p,q))
R=np.array(R); m=np.median(R); s=1.48*np.median(abs(R-m)); print('sum at place %.0f; random median %.0f, scatter %.0f; share of random places as high %.3f; sigma over median %.1f'%(v,m,s,(R>=v).mean(),(v-m)/s),'smoothed S/N max within 1 arcsec %.1f'%G[Y-4:Y+5,X-4:X+5].max(),'depth',round(cal['depth'],2))

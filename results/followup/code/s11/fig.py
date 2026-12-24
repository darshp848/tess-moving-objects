from mf import *
from search.clib import direct
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
h,S=pickle.load(open(SC/'orbit_g3.pkl','rb')); h1,Sj=pickle.load(open(SC/'orbit_h.pkl','rb')); fig,ax=plt.subplots(2,3,figsize=(12,8.4)); ax=ax.ravel()
from search import joint
F1=stack.Field(D,'fast'); M=orbit.Model(F1,h1['x'],h1['y']); q=S['chain'][S['chain_z'].argmax()][None]; F2=stack.Field(SC/'s0037_1_2','fast'); fa=joint.Far(F2,json.load(open(SC/'hit37.json')),S['frame'])
for a,(F,P,t) in zip(ax,((F1,M.path(q)[0],'TESS Sector 11, moving with the orbit'),(F2,fa.path(q)[0],'TESS Sector 37'))):
    k=np.arange(-8,9); X,Y=[z.ravel() for z in np.meshgrid(k,k)]; n,w=direct(F.N,F.D,P[None,:,0]+X[:,None],P[None,:,1]+Y[:,None],np.zeros(len(F.t),'i4'),1,clean.UN,clean.UD); I=(n[:,0]/np.sqrt(w[:,0])).reshape(17,17); a.imshow(I,origin='lower',cmap='gray',extent=[-8.5,8.5,-8.5,8.5]); a.set_title(f'{t}\nmatched S/N map, pixels of 21"',fontsize=9)
C=f.Cloud(S,400,-900,20,h=4.); R=[r for r in json.load(open(SC/'dec_all.json')) if '180523' in r['ref']]; g=np.arange(-30,30.1,.4); GX,GY=np.meshgrid(g,g)
def st(mode):
    n=w=0; t0=np.mean([r['mjd'] for r in R]); r0,d0,_,_=C.middle(t0,'decam')
    for r in R:
        F=pickle.load(open(SC/f"fr_{r['ref']}.pkl",'rb')); ra,de,_,_=C.middle(r['mjd'],'decam') if mode else (r0,d0,0,0); c=np.cos(np.radians(de)); dx=(ra-r['ra'])*c*3600; dy=(de-r['de'])*3600; V=np.where(F.good,F.D,0); s=10**(-.4*(F.sb-22.5))*10**(.4*(EXP[r['band']]-20.55)); V=V*10**(.4*(EXP[r['band']]-20.55)); co=[(GY+dy+HALF)/PX,(GX+dx+HALF)/PX]; n=n+map_coordinates(V,co,order=1)/s**2; w=w+map_coordinates(F.good.astype(float),co,order=1)/s**2
    k=1.2/PX; return gaussian_filter(n,k)/np.maximum(gaussian_filter(w,k),1e-9),gaussian_filter(w,k)
for a,m,t in ((ax[2],1,'DECam 23 May 2018, 9 frames, moving with the orbit'),(ax[3],0,'same frames, not moved')):
    I,w=st(m); I=np.where(w>.35*w.max(),I,np.nan); s=1.48*np.nanmedian(np.abs(I-np.nanmedian(I))); a.imshow(I,origin='lower',extent=[-30,30,-30,30],cmap='gray',vmin=-2*s,vmax=9*s); a.set_title(t+'\nstars masked (white), smoothed 1.2", arcsec',fontsize=9)
for a,(n,m,src,b) in zip(ax[4:],(('VST 18 March 2019 g',58560.38992,'32.044','g'),('DECam 15 Feb 2019 g',58529.3215,'190215_074213','g'))):
    import ap; ap.MK=(1.,1.25); ra,de,_,_=C.middle(m,'decam'); F=Frame(vst(SC/'vst'/f'IMG.{src}.fits',ra,de) if 'VST' in n else decam(src,ra,de),ra,de,b); k=np.abs(F.g)<30; I=F.smooth(1.2)[np.ix_(k,k)]; s=1.48*np.nanmedian(np.abs(I-np.nanmedian(I))); a.imshow(I,origin='lower',extent=[-30,30,-30,30],cmap='gray',vmin=-2*s,vmax=6*s); a.set_title(n+(' (rule 9)' if 'VST' in n else ' (weak, not accepted)')+'\npredicted place in the middle',fontsize=9)
for a in ax[2:]: a.plot([-9,-5],[0,0],'r-',[5,9],[0,0],'r-',lw=1)
fig.tight_layout(); fig.savefig('/home/user/tess-moving-objects/results/followup/s11peak.png',dpi=75)

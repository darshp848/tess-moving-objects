"""Place of the excess near (E,N) in the binned maps: centroid of the 6 arcsec map, and sky place."""
import sys,json; from orb import *; from scipy.ndimage import gaussian_filter,median_filter,map_coordinates
import warnings; warnings.filterwarnings('ignore'); PSB=.262*4
def lmap(im,chip,fws=(3,6,12,20)):
    Z=np.load(D+f'out/bin_{im}_{chip}.npz'); f,g,E,N=[Z[k] for k in 'fgEN']; good=g>8; v=np.where(good,f/np.maximum(g,1),0); e_=int(15/PSB); good[:e_]=good[-e_:]=False; good[:,:e_]=good[:,-e_:]=False; b=10; H,W=v.shape; h,w_=H//b,W//b; q_=np.where(good,v,np.nan)[:h*b,:w_*b].reshape(h,b,w_,b); bl=np.nanmedian(q_,axis=(1,3)); bl=np.where(np.isfinite(bl),bl,np.nanmedian(bl)); bl=median_filter(bl,11,mode='nearest'); yy,xx=np.indices(v.shape); bg=map_coordinates(bl,[(yy-4.5)/b,(xx-4.5)/b],order=1,mode='nearest'); u=np.where(good,(v-bg)*16,0); out={}
    for fw in fws:
        sg=fw/2.355/PSB; b_=gaussian_filter(good.astype(float),sg); G=np.where(b_>.4,gaussian_filter(u,sg)/np.maximum(b_,1e-3),np.nan); G-=np.nanmedian(G); out[fw]=G/(1.48*np.nanmedian(abs(G)))
    return out,good,E,N,json.loads(str(Z['z'])),u
if __name__=='__main__':
    im,chip,e0,n0=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); q=[x for x in json.load(open(D+'out/pred_cloud2.json')) if x['image']==im][0]
    M,good,E,N,z,u=lmap(im,chip)
    for fw in (3,6,12):
        S=M[fw]; r=np.hypot(E-e0,N-n0)<10; T=np.where(r,S,np.nan); j,i=np.unravel_index(np.nanargmax(T),S.shape); k=np.hypot(E-E[j,i],N-N[j,i])<fw/2+1.5; w=np.clip(np.nan_to_num(S[k]),0,None); e,n=(w*E[k]).sum()/w.sum(),(w*N[k]).sum()/w.sum(); print(im,fw,'S/N %.1f at E %.1f N %.1f'%(S[j,i],e,n),'RA %.5f Dec %.5f'%(q['ra']+e/3600/np.cos(np.radians(q['dec'])),q['dec']+n/3600),'good share within 6 arcsec %.2f'%good[np.hypot(E-e,N-n)<6].mean())

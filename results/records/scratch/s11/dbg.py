from env import *
from search import followup as f
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,1500,-100,115)
for ref in ('190227_092325','190215_074213','190715_015718','190715_015919','190814_002000'):
    J=json.load(open(SC/f'dg_{ref}.json')); D_=J['det']; A={k:np.array([d.get(k,np.nan) for d in D_],float) for k in ('sn','mag','n_other','max_other','near_orbit','x','y')}
    q=(A['n_other']>=2)&(A['max_other']<.25*A['sn']); print(ref,len(D_),'transient-like',q.sum(),'edge x<6 or >2040',(q&((A['x']<6)|(A['x']>2040))).sum())
    e=q&(A['x']>6)&(A['x']<2040)&(A['y']>6)&(A['y']<4087); print('   interior',e.sum(),'mag hist',np.histogram(A['mag'][e],[14,17,18,19,20,21,22,23,24])[0])
    U=C.at(J['mjd'],'decam'); ra,de=known.unit2sky(U); on=np.zeros(len(ra),bool); good=on.copy()
    for c in J['chips']:
        a,w=f.ccd_image(c,'ls-dr10',SC/'ccd'); x,y=w.all_world2pix(ra,de,0); H,W=a.shape; k=(x>8)&(x<W-9)&(y>8)&(y<H-9); on|=k; a=np.array(a); g=np.zeros(len(ra),bool); ix,iy=np.rint(x[k]).astype(int),np.rint(y[k]).astype(int); g[np.where(k)[0]]=[np.isfinite(a[j-3:j+4,i-3:i+4]).all() and (a[j-3:j+4,i-3:i+4]!=0).all() for i,j in zip(ix,iy)]; good|=g
        i0,j0=np.median(ix) if len(ix) else 0,np.median(iy) if len(iy) else 0
    print('   orbits on loaded chips',on.mean().round(3),'on good pixels',good.mean().round(3))

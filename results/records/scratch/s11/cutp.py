from ap import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
h,S=pickle.load(open(SC/'orbit_h.pkl','rb')); C=f.Cloud(S,1500,-100,115)
L=[('DECam 15 Feb g',58529.3215,'190215_074213','g'),('DECam 27 Feb i',58541.3918,'190227_092325','i'),('VST 13 Mar r',58555.39218,'31.890','r'),('VST 18 Mar g',58560.38992,'32.044','g')]
fig,ax=plt.subplots(3,4,figsize=(16,12))
for j,(n,m,src,b) in enumerate(L):
    ra,de,_,_=C.middle(m,'decam'); E,N=f.offsets(C.at(m,'decam'),ra,de); F=None
    for tag in ('',):
        try: F=Frame(vst(SC/'vst'/f'IMG.{src}.fits',ra,de) if 'VST' in n else decam(src,ra,de),ra,de,b); pickle.dump((F,E,N),open(SC/f'fh_{src}.pkl','wb'))
        except Exception as e: print(n,'fail',type(e).__name__,e); import traceback; traceback.print_exc(); continue
    k=np.abs(F.g)<45; ex=[-45,45,-45,45]; sd=10**(-.4*(F.sb-22.5)); V=F.V[np.ix_(k,k)]; V=V-np.median(V)
    ax[0,j].imshow(V,origin='lower',extent=ex,cmap='gray',vmin=-2*sd,vmax=8*sd); ax[1,j].imshow(np.where(F.good,F.D,np.nan)[np.ix_(k,k)],origin='lower',extent=ex,cmap='gray',vmin=-2*sd,vmax=4*sd); ax[2,j].imshow(F.smooth(1.5)[np.ix_(k,k)],origin='lower',extent=ex,cmap='gray')
    for a in ax[:,j]: a.plot(np.percentile(E,[1,99]),[np.median(N[np.argsort(E)[:30]]),np.median(N[np.argsort(E)[-30:]])],'r-',lw=.6); a.set_title(n,fontsize=9)
    # DR10 sources near region brighter than 22
    T=F.T; c=np.cos(np.radians(de)); e=(T[:,0]-ra)*c*3600; nn=(T[:,1]-de)*3600; q=(np.abs(e)<30)&(np.abs(nn)<8)&(T[:,2:6].max(1)>.6); print(n,'DR10 sources near the line',[(round(a),round(b_),np.round(t,1).tolist()) for a,b_,t in zip(e[q],nn[q],T[q,2:6])])
    # sources on the frame above expectation /4 in the box, flux in 1.5" radius
    M=F.smooth(.6)
fig.tight_layout(); fig.savefig('cutp.png',dpi=60)

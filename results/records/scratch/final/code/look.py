import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from measA import LIST,V2; import measB as B,json; from astropy.time import Time
R=json.load(open('../dat/B.json')); fig,ax=plt.subplots(3,11,figsize=(33,9.5))
for n,(k,c) in enumerate(LIST):
    F=B.Frame(c); r=R[k]; P,*_=B.build(F); d,v,X,Y=F.cut(r['x'],r['y'],12); s=1/np.sqrt(F.ivm); m=P.at(r['x']-X,r['y']-Y)*r['flux']
    ax[0,n].imshow(d,origin='lower',vmin=-3*s,vmax=8*s,cmap='gray'); ax[0,n].set_title(k+' '+V2[k]['filter'],fontsize=13); ax[1,n].imshow(v<=0,origin='lower',cmap='gray'); ax[2,n].imshow(d-m,origin='lower',vmin=-3*s,vmax=8*s,cmap='gray')
for a in ax.ravel(): a.set_xticks([]); a.set_yticks([])
plt.tight_layout(); plt.savefig('../look.png',dpi=45)

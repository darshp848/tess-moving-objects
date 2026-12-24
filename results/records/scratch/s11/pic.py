from mf import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
refs=sys.argv[2:]; h,S=pickle.load(open(SC/sys.argv[1],'rb')); C=f.Cloud(S,800,-900,850,h=4.); T={r['ref']:r for r in json.load(open(SC/'dec_all.json'))}
fig,ax=plt.subplots(2,len(refs),figsize=(6*len(refs),12)); ax=ax.reshape(2,-1)
for j,ref in enumerate(refs):
    r=T[ref]; F=pickle.load(open(SC/f'fr_{ref}.pkl','rb')); E,N=f.offsets(C.at(r['mjd'],'decam'),r['ra'],r['de']); sd=10**(-.4*(F.sb-22.5)); V=F.V-np.median(F.V[F.good]); ex=[-80,80,-80,80]; k=np.abs(F.g)<80
    ax[0,j].imshow(gaussian_filter(V,1)[np.ix_(k,k)],origin='lower',extent=ex,cmap='gray',vmin=-sd,vmax=4*sd); ax[1,j].imshow(F.smooth(2.)[np.ix_(k,k)],origin='lower',extent=ex,cmap='gray',vmin=-.15*sd,vmax=.4*sd)
    for a in ax[:,j]: a.plot(E,N,'r.',ms=.7,alpha=.4); a.set_title(ref+' '+r['band'],fontsize=9)
fig.tight_layout(); fig.savefig('pic.png',dpi=55)

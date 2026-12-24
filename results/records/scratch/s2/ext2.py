from ext import *
x=np.load(sys.argv[1]); R=[r for r in IM if -16.5<=r['day']<=16.5 and os.path.exists('ztf/'+r['image'].replace('_sciimg','')+'_scimrefdiffimg.fits.fz')]
ep=[obs(r['mjd']+15/86400,'ztf') for r in R]; S0=sky(x[None],ep)[:,:,0]; par=[]
for i,r in enumerate(R):
    try: a,c=raw(r,*S0[i],half=100)
    except Exception as e: continue
    a,c=np.nan_to_num(a),np.nan_to_num(c)
    if (c>0).mean()<.5: continue
    par.append((r['day'],r['filt'],a,c))
day=np.array([p[0] for p in par]); A=np.array([p[2] for p in par]);C_=np.array([p[3] for p in par]); fl=np.array([p[1] for p in par]); np.savez('ext2.npz',A=A,C=C_,day=day)
sel=[('all',day>-99),('day<0',day<0),('0..3.5',(day>=0)&(day<3.5)),('3.5..9',(day>=3.5)&(day<9)),('9..17',day>9),('r',fl=='zr')]
fig,ax=plt.subplots(2,6,figsize=(30,11)); e=100
yy,xx=np.mgrid[-100:101,-100:101]
for j,(t,s) in enumerate(sel):
    P,Q=A[s].sum(0),C_[s].sum(0)
    for k,sg in enumerate((1.5,4)):
        g=gaussian_filter(P,sg)/np.maximum(gaussian_filter(Q,sg),1e-9); sd=1.48*np.median(abs(g-np.median(g))); ax[k,j].imshow((g-np.median(g))/sd,origin='lower',extent=(-e,e,-e,e),vmin=-3,vmax=7); ax[k,j].set_xlim(-60,60);ax[k,j].set_ylim(-60,60);ax[k,j].set_title(f'{t} n{s.sum()} sig{sg}')
P,Q=A.sum(0),C_.sum(0); ok=Q>.3*np.median(Q)
def ap(cx,cy,rad):
    m=np.hypot(xx-cx,yy-cy)<rad; 
    return np.nan if ok[m].mean()<.98 else P[m].sum()/Q[m].sum()*np.pi*rad**2/1.012**2
for cx,cy in ((0,0),(6,4),(14,7)):
  for rad in (2,3,5,8,12,16,20,25):
    c=np.array([ap(a,b,rad) for a in range(-75,80,max(4,rad)) for b in range(-75,80,max(4,rad)) if np.hypot(a-cx,b-cy)>rad+25]); c=c[np.isfinite(c)]; f=ap(cx,cy,rad)-np.median(c); sd=1.48*np.median(abs(c-np.median(c))); print((cx,cy),rad,len(c),'flux %.2f S/N %.1f'%(f,f/sd),'r mag %.2f'%(25-2.5*np.log10(max(f,1e-3))))
plt.tight_layout(); plt.savefig('ext2.png',dpi=45)

from img import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from scipy.ndimage import gaussian_filter
ra,de=230.437508,-40.468277; L=[('c4d_190216_083251_%s_28','g','f 2019 g'),('decam-1110894-S17','g','2022 g'),('decam-1110894-S18','g','2022 g b'),('decam-417595-S24','r','2015 r'),('decam-417596-S24','r','2015 r'),('decam-620928-S3','z','2017 z'),('decam-651348-S3','g','2017 g'),('decam-620928-S10','z','2017 z b')]
fig,ax=plt.subplots(2,4,figsize=(14,7.4)); n=0
for (nm,b,t) in L:
    try: q=Im(nm,ra,de,58530.,'feb',330,band=b)
    except Exception as e: print(nm,'no',str(e)[:60]); continue
    a=ax.flat[n]; n+=1; k=(abs(q.E)<16)&(abs(q.N)<16); s=q.d; v=1.48*np.median(abs(s[k])); a.scatter(q.E[k],q.N[k],c=np.clip(s[k]/v,-3,8),s=14,marker='s',cmap='gray_r'); a.plot([-3,-1.2,np.nan,1.2,3],[0]*5,'r'); a.set_xlim(15,-15); a.set_ylim(-15,15); a.set_title(t+' S/N %.1f'%q.at(0,0)[0]); print(nm,q.at(0,0),q.mag(q.fl)[tuple(np.unravel_index((q.E**2+q.N**2).argmin(),q.E.shape))])
plt.tight_layout(); plt.savefig(D+'look1.png',dpi=60)

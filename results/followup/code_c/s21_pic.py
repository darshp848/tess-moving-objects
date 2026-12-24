"""Picture: three Bok places with another night below, and the ZTF stacks along the final orbit. Orbit file."""
from s21_img import *; from s21_joint import season_set; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from scipy.ndimage import map_coordinates
p=np.load(S+'ch5_best.npy'); I=[]
for k,o in (('ksb_160313_052110','ksb_170227'),('ksb_170302_080645','ksb_160211'),('ksb_180221_090025','ksb_160404')):
    r=[x for f in ('vn.json','vn2.json') for x in json.load(open(S+f)) if x['image']==k][-1]; q=[x for x in json.load(open(S+'pos.json')) if x[0]==k][0]; I.append((k,r['ccd'],r['band'],q[2],q[3],o))
def cutx(c,ra,de,h=20.):
    G,w,a,bad,sd=snmap(c); n=np.arange(-h,h+.01,.4); E,N=np.meshgrid(n,n); x,y=w.all_world2pix(ra+E/3600/np.cos(np.radians(de)),de+N/3600,0); g=map_coordinates(gaussian_filter(a,.8),[y,x],order=1,cval=np.nan); return g/(1.48*np.nanmedian(abs(g-np.nanmedian(g))))
f,ax=plt.subplots(2,4,figsize=(13,6.6)); K=dict(origin='lower',extent=[20,-20,-20,20],cmap='gray',vmin=-3,vmax=8)
for j,(k,c,b,ra,de,o) in enumerate(I):
    ax[0,j].imshow(cutx(c,ra,de)[:,::-1],**K); ax[0,j].set_title(f'20{k[4:6]}-{k[6:8]}-{k[8:10]} {b}',fontsize=10); L=[l for l in lst(ra,de) if l[1].startswith(o)][0]; ax[1,j].imshow(cutx(L[0],ra,de)[:,::-1],**K); ax[1,j].set_title(f'same place, 20{L[1][4:6]}-{L[1][6:8]}-{L[1][8:10]} {L[2]}',fontsize=10)
    for a in ax[:,j]: a.add_patch(plt.Circle((0,0),4,fill=False,color='tab:orange'))
Z=season_set(); n=np.arange(-20,20.1,.5); K2=dict(K,vmin=-4,vmax=12)
for a,m,t in ((ax[0,3],abs(Z.day)<33,'fitted: +-32 d'),(ax[1,3],abs(Z.day)>=33,'days -95 to -32, 32 to 148')):
    s=Z.sub(m); EN=s.en(p[None]); M=np.array([[s.sn(None,(x,y),EN)[0][0] for x in n] for y in n]); a.imshow(M[:,::-1],**K2); a.set_title(f'ZTF {t}: {s.n} images, S/N {M[40,40]:.1f}',fontsize=9)
for a in ax.ravel(): a.tick_params(labelsize=7)
f.suptitle('S21 1-1 (1334, 1213): Bok 90prime above, other nights below; ZTF on the orbit (arcsec, north up, east left)',fontsize=11); f.tight_layout(); R='/home/user/tess-moving-objects/results/followup/'; f.savefig(R+'s0021_1334_1213_ground.png',dpi=80)
json.dump(dict(note='best orbit from the TESS track, 204 ZTF images and 3 Bok places; barycentric ICRF, au and au/day; epoch JD TDB',epoch=orb.T0,state=orb.state(p).tolist(),bok=json.load(open(S+'pos.json')),ztf_images=[r['image'] for r in Z.rows]),open(R+'s0021_1334_1213_orbit.json','w'),indent=0)
for b in ('zg','zr'): s=Z.sub(Z.filt==b); q,a,w=s.sn(p[None]); print(b,s.n,'S/N %.1f mag %.2f'%(q[0],25+dict(zg=.5,zr=0)[b]-2.5*np.log10(a[0]/w[0])))

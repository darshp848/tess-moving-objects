"""Picture: the three DECam places with an image of another night below, and the ZTF stack along the final orbit."""
from s30_img import *; from s30_joint import season_set; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
p=np.load(S+'ch6_best.npy'); I=[('c4d_140818_052521','decam-349301-S4','r',334.159375,-44.735888,'c4d_150606'),('c4d_140924_023642','decam-361581-S9','r',331.631688,-44.777469,'c4d_150606'),('c4d_180908_040259','decam-770619-N31','g',13.087133,-18.293036,'c4d_171118')]
def cutx(c,ra,de,h=15.):
    G,w,a,bad,sd=snmap(c); n=np.arange(-h,h+.01,.25); E,N=np.meshgrid(n,n); x,y=w.all_world2pix(ra+E/3600/np.cos(np.radians(de)),de+N/3600,0); from scipy.ndimage import map_coordinates; g=map_coordinates(gaussian_filter(a,.7),[y,x],order=1,cval=np.nan); return g/(1.48*np.nanmedian(abs(g-np.nanmedian(g))))
f,ax=plt.subplots(2,4,figsize=(13,6.6)); K=dict(origin='lower',extent=[15,-15,-15,15],cmap='gray',vmin=-3,vmax=12)
for j,(k,c,b,ra,de,o) in enumerate(I):
    ax[0,j].imshow(cutx(c,ra,de)[:,::-1],**K); ax[0,j].set_title(f'20{k[4:6]}-{k[6:8]}-{k[8:10]} {b}',fontsize=10); L=[l for l in lst(ra,de) if l[1].startswith(o) and l[2]==b][0]; ax[1,j].imshow(cutx(L[0],ra,de)[:,::-1],**K); ax[1,j].set_title(f'same place, 20{L[1][4:6]}-{L[1][6:8]}-{L[1][8:10]} {b}',fontsize=10)
    for a in ax[:,j]: a.add_patch(plt.Circle((0,0),3,fill=False,color='tab:orange'))
Z=season_set(); n=np.arange(-20,20.1,.5); EN=Z.en(p[None]); M=np.array([[Z.sn(None,(x,y),EN)[0][0] for x in n] for y in n]); K2=dict(origin='lower',extent=[20,-20,-20,20],cmap='gray',vmin=-4,vmax=12)
ax[0,3].imshow(M[:,::-1],**K2); ax[0,3].set_title(f'ZTF 2020-21, {Z.n} images on the orbit, S/N {M[40,40]:.1f}',fontsize=9); r=season_set(); o=Z.sub(np.arange(Z.n)%2==0); E2=o.en(p[None]); M2=np.array([[o.sn(None,(x,y),E2)[0][0] for x in n] for y in n]); ax[1,3].imshow(M2[:,::-1],**K2); ax[1,3].set_title(f'every second ZTF image, S/N {M2[40,40]:.1f}',fontsize=9)
for a in ax.ravel(): a.tick_params(labelsize=7)
f.suptitle('S30 1-3 peak = GCT0088: DECam above, other nights below (arcsec, north up, east left)',fontsize=11); f.tight_layout(); f.savefig('/home/user/tess-moving-objects/results/followup/s0030_794_1341_ground.png',dpi=80)
st=orb.state(p)
for m in (56887.2,56924.1,58369.17,59129.):
    s=orb.link.propagate(st[:3],st[3:],orb.T0,np.array([m+2400000.5]),orb.TG[0],orb.PG,orb.link.MASS)[0]; e=orb.obs(m,'geo')[1]; h=s[:3]-orb.PG[int(round(m+2400000.5-orb.TG[0])),0]; R,De=np.linalg.norm(h),np.linalg.norm(s[:3]-e); print(m,'r %.3f delta %.3f 5log %.2f'%(R,De,5*np.log10(R*De)),'phase %.1f'%np.degrees(np.arccos(h@(s[:3]-e)/R/De)))
for d in ('2020-10-07','2026-12-25','2027-08-01'): q=orb.sky(np.load(S+'ch6.npy')[::40],[orb.obs(orb.Time(d).mjd,'geo')])[0]; print(d,'%.5f %.5f'%tuple(np.median(q,1)),'sd %.2f %.2f'%tuple(q.std(1)*3600))
json.dump(dict(note='best orbit from TESS track, 166 ZTF images, 3 DECam places; barycentric ICRF, au and au/day; epoch JD TDB',epoch=orb.T0,state=st.tolist(),decam=json.load(open(S+'pos.json')),object='GCT0088 (SkyDex)'),open('/home/user/tess-moving-objects/results/followup/s0030_794_1341_orbit.json','w'),indent=1)

import data,sys,json; from tst import *; from band import other; from scipy.ndimage import map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P=sorted(data.P); chip={}; 
for f in ('vw1.json',): chip={o['image']:o['chip'] for o in json.load(open(S+f))}
n=22; fig,ax=plt.subplots(2,7,figsize=(14,4.7))
def cut(G,w,ra,de):
    r=np.arange(-n,n+1)*.262/3600; E,N=np.meshgrid(r,r); X,Y=w.all_world2pix(ra+E/np.cos(np.radians(de)),de+N,0)
    if X.min()<2 or Y.min()<2 or X.max()>G.shape[1]-3 or Y.max()>G.shape[0]-3: return None
    y0,x0=int(Y.min())-2,int(X.min())-2; return map_coordinates(G[y0:int(Y.max())+3,x0:int(X.max())+3],[Y-y0,X-x0],order=1)
def norm(z): z=z-np.median(z); return z/(1.48*np.median(abs(z)))
for c,p in enumerate(P):
    k=p[8]; G,w,a,bad,sd=snmap(chip[k]); z=norm(cut(a,w,p[1],p[2])); st=[]
    for l in lst(p[1],p[2]):
        if l[1][4:10]==k[4:10] or len(st)>=6: continue
        try:
            b=A.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{l[0]}',timeout=120).content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
            import io; h=fits.open(io.BytesIO(b))[-1]; q=cut(np.array(h.data,'f4'),WCS(h.header),p[1],p[2])
            if q is not None and np.std(q)>0: st.append(norm(q))
        except Exception as e: print(repr(e)[:80])
    for r,(im,t) in enumerate(((z,f'20{k[4:6]}-{k[6:8]}-{k[8:10]} {p[5]}  S/N {p[7]}'),(np.median(st,0)*np.sqrt(len(st)),f'same place, {len(st)} other images'))):
        q=ax[r,c]; q.imshow(im[:,::-1],origin='lower',vmin=-3,vmax=9,cmap='gray'); q.set_title(t,fontsize=9); q.axis('off'); q.plot([n-10,n-5],[n,n],'c-',lw=1); q.plot([n,n],[n+5,n+10],'c-',lw=1)
    print(k,flush=True)
fig.suptitle('S3 1-3 (373.7, 1776.3) = 2026 XB1: DECam images at the measured places (11.8 arcsec wide, north up, east left). Lower row: median of images from other nights',fontsize=9); fig.tight_layout(); fig.savefig('/home/user/tess-moving-objects/results/followup/s0003_374_1776_decam.png',dpi=80)

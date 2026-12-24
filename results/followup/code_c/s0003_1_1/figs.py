import sys; from pk import *; from scipy.ndimage import map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
if PKN=='P':
    s=json.load(open(W+'final_P.json')); keep=['c4d_151227_012405','c4d_161002_043951','c4d_161002_044353','c4d_180812_052650','c4d_180903_091430','c4d_180907_062932','c4d_180908_051728','c4d_191009_035640','c4d_201025_030242','c4d_201121_010354']; I=[(d['image'],d['ra'],d['dec'],'S/N %.0f'%d['sn']) for d in s if d['image'] in keep]; out='s0003_1_1_2023_1984_decam.png'; t='S3 1-1 (2022.9, 1983.5)'
else: I=[('c4d_180907_054921',14.481663,-16.657697,'S/N 10'),('c4d_180907_055029',14.481648,-16.657707,'S/N 6.9'),('c4d_180911_033933'and'c4d_180911_034044',14.415996,-16.705531,'S/N 6.7'),('c4d_180911_034246',14.415965,-16.705550,'S/N 6.4')]; out='s0003_1_1_1311_1566_decam.png'; t='S3 1-1 (1311.0, 1565.8)'
n=22; f,ax=plt.subplots(2,len(I),figsize=(2.1*len(I),4.9),squeeze=False)
def cut(l,ra,de):
    a,w,_=load(l); r=np.arange(-n,n+1)*.262/3600; E,N=np.meshgrid(r,r); X,Y=w.all_world2pix(ra+E/np.cos(np.radians(de)),de+N,0)
    if X.min()<2 or Y.min()<2 or X.max()>a.shape[1]-3 or Y.max()>a.shape[0]-3: return None
    y0,x0=int(Y.min())-2,int(X.min())-2; z=map_coordinates(a[y0:int(Y.max())+3,x0:int(X.max())+3],[Y-y0,X-x0],order=1); z=z-np.median(z); s=1.48*np.median(abs(z)); return z/s if s>0 else None
for c,(k,ra,de,sn) in enumerate(I):
    L=lst2(ra,de); l=[x for x in L if x['image']==k][0]; z=cut(l,ra,de); st=[]
    for x in sorted([x for x in L if abs(x['mjd']-l['mjd'])>.6 and x['band'] in 'gri'],key=lambda x:(x['band']!=l['band'],-x['exp']))[:7]:
        try: q=cut(x,ra,de)
        except Exception: q=None
        if q is not None: st.append(q)
    if PKN=='Q': 
        from scipy.ndimage import gaussian_filter; z=gaussian_filter(z,.8); z/=1.48*np.median(abs(z))
    for r,(im,ti) in enumerate(((z,f'20{k[4:6]}-{k[6:8]}-{k[8:10]} {l["band"]}, {sn}'),(np.median(st,0)*np.sqrt(len(st)) if st else z*0,f'same place, {len(st)} others'))):
        q=ax[r,c]; q.imshow(im[:,::-1],origin='lower',vmin=-3,vmax=9 if PKN=='P' else 6,cmap='gray'); q.set_title(ti,fontsize=8); q.axis('off'); q.plot([n-11,n-6],[n,n],'c-',lw=1); q.plot([n,n],[n+6,n+11],'c-',lw=1)
f.suptitle(t+': DECam, 11.8 arcsec wide, north up, east left. Lower row: median of other nights'+('; upper row lightly smoothed' if PKN=='Q' else ''),fontsize=8); f.tight_layout(); f.savefig('/home/user/tess-moving-objects/results/followup/'+out,dpi=80)

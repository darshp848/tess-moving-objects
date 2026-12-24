S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,numpy as np; sys.path.insert(0,S); import d18; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
I=[('c4d_170316_070319','z',194.730710,24.709382),('c4d_170329_051349','g',194.478908,24.828043),('c4d_170329_051504','r',194.478812,24.828033),('c4d_170522_013310','g',193.51070,24.93196),('c4d_180214_080406','r',196.553749,23.804177),('c4d_180314_062626','r',196.140397,24.143535),('c4d_180314_062753','g',196.140333,24.143510),('c4d_210220_090216','i',200.537691,22.166594),('c4d_210601_010217','i',198.800931,22.697414),('c4d_210601_010557','i',198.800893,22.697386)]
f,ax=plt.subplots(2,10,figsize=(20,4.6)); n=22
for c,(k,b,ra,de) in enumerate(I):
    L=sorted(set(d18.lst(ra,de))); me=[l for l in L if l[1]==k][0]; st=[]
    def cut(l):
        a,w=d18.ccd(l); r=(np.arange(-n,n+1))*.262/3600; E,N=np.meshgrid(r,r); X,Y=w.all_world2pix(ra+E/np.cos(np.radians(de)),de+N,0); from scipy.ndimage import map_coordinates; a=np.where(np.isfinite(a),a,0).astype(float); y0,x0=int(max(Y.min()-3,0)),int(max(X.min()-3,0)); s=a[y0:int(Y.max())+4,x0:int(X.max())+4]
        if (X.min()<3)|(Y.min()<3)|(X.max()>a.shape[1]-4)|(Y.max()>a.shape[0]-4): return None
        z=map_coordinates(s,[Y-y0,X-x0],order=1); z-=np.median(z); return z/(1.48*np.median(abs(z)))
    for l in L:
        if l[1][4:10]!=k[4:10] and len(st)<8:
            try: z=cut(l[0])
            except Exception: z=None
            if z is not None: st.append(np.clip(z,-6,12))
    for r,(z,t) in enumerate(((cut(me[0]),f'20{k[4:6]}-{k[6:8]}-{k[8:10]} {b}'),(np.mean(st,0)*np.sqrt(len(st)),f'same place, {len(st)} other images'))):
        a=ax[r,c]; a.imshow(z[:,::-1],origin='lower',vmin=-3,vmax=9,cmap='gray'); a.set_title(t,fontsize=9); a.axis('off'); a.plot([n-9,n-4],[n,n],'c-',lw=.8); a.plot([n,n],[n+4,n+9],'c-',lw=.8)
f.suptitle('Peak 3: DECam exposures at the measured places (11.8 arcsec wide, north up, east left). Lower row: mean of images from other nights',fontsize=10); f.tight_layout(); f.savefig('/home/user/tess-moving-objects/results/followup/peak3_decam.png',dpi=65)

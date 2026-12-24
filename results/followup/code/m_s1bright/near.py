import json,sys; from look import *
im=sys.argv[1]; q=json.load(open(D+f'out/look_{im}.json')); r0,d0=q['place']; print('unmatched in cutout:',[{k:p[k] for k in ('E','N','sn','mag','width','oth','coadd')} for p in q['other']])
size=float(sys.argv[2]) if len(sys.argv)>2 else .1; a,w,h=smcut.get(im,r0,d0,size); sn,G,n,s=det.smap(a,w,q['cal']['fwhm']); P=det.peaks(sn,G,s,w,3.)
for p in P:
    e,n_=det.off(p['ra'],p['dec'],r0,d0)
    if np.hypot(e,n_)<30: print('peak E %.1f N %.1f S/N %.1f mag %.2f width %.2f'%(e,n_,p['sn'],q['cal']['zp']-2.5*np.log10(p['flux']),p['m2']/q['cal']['m2']))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(15,5)); x,y=w.all_world2pix(r0,d0,0); x,y=int(x),int(y)
c=s[max(0,y-60):y+61,max(0,x-60):x+61]; ax[0].imshow(c,origin='lower',vmin=-60,vmax=200,cmap='gray',extent=[-60,60,-60,60]); ax[0].set_title(im+' px')
S=sn[max(0,y-60):y+61,max(0,x-60):x+61]; ax[1].imshow(S,origin='lower',vmin=-3,vmax=8,cmap='gray',extent=[-60,60,-60,60])
ca,cw,cb=det.coadd(r0,d0,min(int(size*3600/.5)+40,1000)); x,y=cw.all_world2pix(r0,d0,0); x,y=int(x),int(y); ax[2].imshow(ca[(cb or 'griz').index('i') if ca.shape[0]==4 else 0][y-60:y+61,x-60:x+61],origin='lower',vmin=-.02,vmax=.2,cmap='gray',extent=[-60,60,-60,60]); [k.plot(0,0,'r+') for k in ax]; plt.tight_layout(); plt.savefig(D+f'out/near_{im}.png',dpi=60)

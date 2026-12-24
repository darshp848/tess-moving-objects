import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from scipy.ndimage import gaussian_filter
D='/root/work/fu11/'; H=(190.,150.); S=.35; fig,ax=plt.subplots(2,4,figsize=(15,7.8)); C={}
def st(ns):
    d=w=0
    for n in ns: z=np.load(D+f'cut_{n}.npz'); d=d+z['D']; w=w+z['w']
    return d/np.sqrt(np.maximum(w,1))
P=[(('z18','r18','g18'),'2018-05-23, z r g, 9 exposures'),(('f19g',),'2019-02-15 g, 90 s'),(('f19i',),'2019-02-27 i, 90 s'),(('f20r',),'2020-02-02 r, 30 s'),(('z18',),'2018-05-23 z (3), 04:49 UT'),(('r18',),'2018-05-23 r (3), 05:00 UT'),(('g18',),'2018-05-23 g (3), 05:04 UT'),(('m21b',),'2021-03-02 i, 109 s')]
for a,(n,t) in zip(ax.ravel(),P):
    d=gaussian_filter(st(n),.9/S); k=1.48*np.median(abs(d-np.median(d))); a.imshow(d/k,vmin=-3,vmax=8,cmap='gray',origin='lower',extent=(-H[0],H[0],-H[1],H[1])); a.set_xlim(-25,25); a.set_ylim(-25,25); a.plot(0,0,'o',mfc='none',mec='#e34948',ms=26,mew=1.3); a.set_title(t,fontsize=10); a.set_xlabel('east offset (arcsec)',fontsize=8); a.tick_params(labelsize=7)
fig.suptitle('S11 (973, 1832): DECam, stars of other nights subtracted, smoothed; circle = place on the joint orbit. Grey scale in S/N (-3 to 8)',fontsize=11); fig.tight_layout(); fig.savefig('/home/user/tess-moving-objects/results/followup/s0011_973_1832_decam.png',dpi=75)

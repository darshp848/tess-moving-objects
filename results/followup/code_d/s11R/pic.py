"""Cutouts of the two images of 27 April 2019 and older images at the two places."""
from q import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P=[(219.006806,-37.534684),(219.006011,-37.534605)]; L=[('c4d_190427_062432','27 Apr 2019 06:24 r'),('c4d_190427_063350','27 Apr 2019 06:34 z'),('c4d_140329_043336','29 Mar 2014 r 150 s'),('c4d_170215_074527','15 Feb 2017 z 90 s')]
fig,ax=plt.subplots(1,4,figsize=(12,3.4))
for a,(r,n) in zip(ax,L):
    m=Im(r,crop=(219.0064,-37.53465,300)); x,y=map(float,m.w.all_world2pix(219.0064,-37.53465,0)); X,Y=int(round(x)),int(round(y)); c=m.a[Y-40:Y+41,X-40:X+41]; s=1.48*np.median(np.abs(c-np.median(c))); a.imshow(c,vmin=-2*s,vmax=8*s,origin='lower',cmap='gray_r'); a.set_title(n,fontsize=9); a.set_xticks([]); a.set_yticks([])
    for (ra,de),col in zip(P,('tab:blue','tab:orange')): u,v=map(float,m.w.all_world2pix(ra,de,0)); a.plot(u-X+40,v-Y+40,'o',mfc='none',mec=col,ms=16,mew=1.2)
fig.suptitle('Peak R: place in r (blue) and in z (orange), 21" fields, detector axes',fontsize=10); fig.tight_layout(); fig.savefig('../../s11_1_2_R_decam.png',dpi=90)

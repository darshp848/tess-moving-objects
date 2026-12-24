"""Forced look at Q in the 7 Sep g image and raw pixels around both images"""
from pk import *
for im,ch,ra,de in (('c4d_180907_054921','decam-770092-N14',14.481676,-16.657546),('c4d_180907_055029','decam-770093-N14',14.481676-.000009,-16.657546-.000007)):
    l=[x for x in lst2(ra,de) if x['image']==im][0]; G,w,a,bd,sd=smap(l,True); x,y=map(float,w.all_world2pix(ra,de,0)); X,Y=int(round(x)),int(round(y)); s=a[Y-14:Y+15,X-14:X+15]; e=1.48*np.median(abs(a[Y-100:Y+100,X-100:X+100])); print(im,l['band'],'x %.1f y %.1f'%(x,y),'smoothed S/N at place %.1f, max in 1 px %.1f'%(G[Y,X],G[Y-1:Y+2,X-1:X+2].max())); print((s[4:25,6:23]/e).round(0).astype(int))

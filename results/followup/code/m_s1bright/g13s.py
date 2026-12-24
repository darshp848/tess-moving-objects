import numpy as np
def snat(k,ra,de,rad):
    x,y=k['w'].all_world2pix(ra,de,0); x=np.atleast_1d(x); y=np.atleast_1d(y); H,W=k['shape']; r=int(np.ceil(rad/.262)); yy,xx=np.mgrid[-r:r+1,-r:r+1]; dk=np.hypot(yy,xx)*.262<=rad; o=[]
    for a,b in zip(x,y):
        a,b=int(round(float(a))),int(round(float(b)))
        if not(r+5<a<W-r-5 and r+5<b<H-r-5) or k['bad'][b-4:b+5,a-4:a+5].any(): o.append(np.nan); continue
        o.append(float(k['sn'][b-r:b+r+1,a-r:a+r+1][dk].max()))
    return np.array(o)

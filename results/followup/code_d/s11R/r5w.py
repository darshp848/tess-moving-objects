import numpy as np; from scipy.optimize import least_squares
def width(m,x,y):
    X,Y=int(round(x)),int(round(y)); r=9; k=m.a[Y-r:Y+r+1,X-r:X+r+1]; yy,xx=np.mgrid[Y-r:Y+r+1,X-r:X+r+1]
    if k.shape!=yy.shape: return np.nan,np.nan
    ok=~m.bad[Y-r:Y+r+1,X-r:X+r+1]&(np.hypot(xx-x,yy-y)<2.2*m.fw)
    try: q=least_squares(lambda p:((p[0]*np.exp(-(xx-p[1])**2/2/p[3]**2-(yy-p[2])**2/2/p[4]**2)+p[5]-k)[ok]),[np.nanmax(k),x,y,m.s,m.s,0.]).x
    except Exception: return np.nan,np.nan
    return abs(q[3])/m.s,abs(q[4])/m.s

import os,sys,json,time
from pathlib import Path
import numpy as np
import scipy.ndimage as nd
from numba import njit,prange,set_num_threads
from astropy.io.fits import Header
from astropy.wcs import WCS
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
set_num_threads(8)
def geom(t,w):
    mid=(t.max()+t.min())/2
    xyz=get_body_barycentric('earth',Time(np.r_[t,mid,mid-.05,mid+.05]+2457000,format='jd',scale='tdb')).xyz.value.T
    ra,dec=np.radians(w.all_pix2world([[49,49]],0)[0])
    u=np.array([[-np.sin(ra),np.cos(ra),0],[-np.sin(dec)*np.cos(ra),-np.sin(dec)*np.sin(ra),np.cos(dec)]])
    q=np.degrees((xyz[-3]-xyz)@u.T)@np.linalg.inv(w.pixel_scale_matrix.T)
    v=(q[-1]-q[-2])/.1
    return t-mid,v,q[:-3]-(t-mid)[:,None]*v
def paths(t,w):
    dt,v,c=geom(t,w)
    mag=np.linalg.norm(v)
    a=np.arctan2(v[1],v[0])
    V=np.mgrid[.95:6.01:.06,-3:3.01:.06].reshape(2,-1).T
    V=V[(np.abs(V[:,1])<.58*V[:,0])&(np.linalg.norm(V,axis=1)<=6)]
    V=V@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
    dist=np.clip(mag/np.linalg.norm(V,axis=1)*.85,22,180)
    return V,dt[None,:,None]*V[:,None,:]+c[None,:,:]/dist[:,None,None]
@njit(parallel=True,cache=True)
def search(F,delta):
    n,h,w=F.shape
    out=np.zeros((len(delta),5))
    for i in prange(len(delta)):
        s=np.zeros((2,h,w),np.float32)
        count=np.zeros((2,h,w),np.int32)
        for k in range(n):
            dx,dy=delta[i,k,0],delta[i,k,1]
            z=int(k>=n//2)
            for y in range(max(2,2-dy),min(h-2,h-2-dy)):
                for x in range(max(2,2-dx),min(w-2,w-2-dx)):
                    f=F[k,y+dy,x+dx]
                    if f==f:
                        s[z,y,x]+=f
                        count[z,y,x]+=1
        best=-1e9
        for y in range(2,h-2):
            for x in range(2,w-2):
                l=count[0,y,x];r=count[1,y,x]
                if min(l,r)<.29*n or l+r<.78*n:continue
                a=s[0,y,x]/np.sqrt(l);b=s[1,y,x]/np.sqrt(r)
                score=(s[0,y,x]+s[1,y,x])/np.sqrt(l+r)
                if score>best and min(a,b)>.3*score:
                    out[i,0]=score;out[i,1]=x;out[i,2]=y;out[i,3]=a;out[i,4]=b
                    best=score
    return out
def scan(F,D):
    return search(np.ascontiguousarray(F,dtype=np.float32),np.rint(D).astype(np.int32))
if __name__=='__main__':
    t=np.linspace(1800,1826,120)
    w=WCS(naxis=2);w.wcs.crval=[90,25];w.wcs.crpix=[50,50];w.wcs.cdelt=[-.00583,.00583]
    V,D=paths(t,w)
    F=np.random.default_rng(42).normal(size=(len(t),100,100)).astype('f')
    p=500
    x,y=np.rint(D[p]+[49,46]).astype(int).T
    F[np.arange(len(t)),y,x]+=3
    o=scan(F,D[:800]);i=o[:,0].argmax()
    print(i,V[i],o[i],len(V));assert i==p and tuple(o[i,1:3])==(49,46)


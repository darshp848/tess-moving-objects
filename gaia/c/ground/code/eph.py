import numpy as np
K=0.01720209895; EPS=np.radians(23.4392911)
def kepler(M,e):
    M=np.mod(M+np.pi,2*np.pi)-np.pi; E=M+e*np.sin(M)
    for _ in range(40): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def helio(a,e,i,om,w,ma,epoch,jd):
    "ecliptic J2000 xyz, shape (...,3). angles deg"
    i,om,w,ma=[np.radians(x) for x in (i,om,w,ma)]
    E=kepler(ma+K*a**-1.5*(jd-epoch),e)
    x=a*(np.cos(E)-e); y=a*np.sqrt(1-e*e)*np.sin(E)
    cw,sw,co,so,ci,si=np.cos(w),np.sin(w),np.cos(om),np.sin(om),np.cos(i),np.sin(i)
    X=(cw*co-sw*so*ci)*x+(-sw*co-cw*so*ci)*y
    Y=(cw*so+sw*co*ci)*x+(-sw*so+cw*co*ci)*y
    Z=sw*si*x+cw*si*y
    return np.stack([X,Y,Z],-1)
def earth(jd):
    jd=np.asarray(jd,float); n=jd-2451545.0
    g=np.radians(357.528+.9856003*n); L=np.radians(280.460+.9856474*n)-np.radians(1.397*n/36525)
    lam=L+np.radians(1.915*np.sin(g)+.020*np.sin(2*g))+np.pi
    R=1.00014-.01671*np.cos(g)-.00014*np.cos(2*g)
    return np.stack([R*np.cos(lam),R*np.sin(lam),0*R],-1)
def obs(h,jd,H,G=0.15):
    E=earth(jd); d=h-E; D=np.linalg.norm(d,axis=-1); r=np.linalg.norm(h,axis=-1); R=np.linalg.norm(E,axis=-1)
    ca=np.clip((r*r+D*D-R*R)/(2*r*D),-1,1); al=np.arccos(ca)
    p1=np.exp(-3.33*np.tan(al/2)**.63); p2=np.exp(-1.87*np.tan(al/2)**1.22)
    V=H+5*np.log10(r*D)-2.5*np.log10((1-G)*p1+G*p2)
    x,y,z=d[...,0],d[...,1],d[...,2]
    ye=y*np.cos(EPS)-z*np.sin(EPS); ze=y*np.sin(EPS)+z*np.cos(EPS)
    ra=np.degrees(np.arctan2(ye,x))%360; dec=np.degrees(np.arcsin(ze/D))
    elat=np.degrees(np.arcsin(z/D)); elon=np.degrees(np.arctan2(y,x))%360
    el=np.degrees(np.arccos(np.clip((R*R+D*D-r*r)/(2*R*D),-1,1)))
    return ra,dec,V,elat,el,r,D
P=np.radians(27.12825); Pa=np.radians(192.85948)
def gal_b(ra,dec):
    ra,dec=np.radians(ra),np.radians(dec)
    return np.degrees(np.arcsin(np.sin(dec)*np.sin(P)+np.cos(dec)*np.cos(P)*np.cos(ra-Pa)))
def gal_l(ra,dec):
    ra,dec=np.radians(ra),np.radians(dec)
    return np.degrees(np.radians(122.93192)-np.arctan2(np.cos(dec)*np.sin(ra-Pa),np.sin(dec)*np.cos(P)-np.cos(dec)*np.sin(P)*np.cos(ra-Pa)))%360

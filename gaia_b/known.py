"""For checking only: which kept detections lie on the JPL track of a known object. usage: known.py prep.npz ephdir"""
import sys,glob,numpy as np
from scipy.interpolate import CubicSpline
def load(f):
    L=open(f).read(); name=[l for l in L.split('\n') if 'Target body name' in l][0][18:50].strip()
    L=L[L.index('$$SOE')+6:L.index('$$EOE')].strip().split('\n'); from datetime import datetime
    jd0=2456863.5  # 2014-07-25 TT
    V=np.array([[float(x) for x in np.array(l.split(','))[[3,4,5,7]]] if 'n.a.' not in l.split(',')[5] else [float(l.split(',')[3]),float(l.split(',')[4]),np.nan,float(l.split(',')[7])] for l in L])
    return name,jd0+0.5*np.arange(len(V)),V
def match(d,f,tol=2.0):
    name,t,V=load(f); a=CubicSpline(t,np.unwrap(V[:,0],period=360)); b=CubicSpline(t,V[:,1])
    dra=((d['ra']-a(d['jd'])+180)%360-180)*np.cos(np.radians(d['dec']))*3600; dd=(d['dec']-b(d['jd']))*3600
    k=np.where(dra**2+dd**2<tol**2)[0]; return name,t,V,k,dra[k],dd[k]
if __name__=='__main__':
    d=dict(np.load(sys.argv[1])); tol=float(sys.argv[3]) if len(sys.argv)>3 else 2.
    for f in sorted(glob.glob(sys.argv[2]+'/*.txt')):
        name,t,V,k,x,y=match(d,f,tol)
        vis=np.split(k,np.where(np.diff(d['jd'][k])>3)[0]+1) if len(k) else []
        print(f"{name:32s} V {np.nanmin(V[:,2]):.1f} n {len(k)} visits {len(vis)} per visit {[len(q) for q in vis]} med dx {np.median(x) if len(k) else 0:.2f} dy {np.median(y) if len(k) else 0:.2f} mad {np.median(abs(x-np.median(x))) if len(k) else 0:.2f} {np.median(abs(y-np.median(y))) if len(k) else 0:.2f} g {np.median(d['g'][k]) if len(k) else 0}")

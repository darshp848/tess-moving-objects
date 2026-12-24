"""Width of the summed TESS image of the unknown source and of the control, along and across the motion (clean segments only)."""
import sys,os,json,numpy as np
which=sys.argv[1]
if which=='ctrl': os.environ.update(RDIR='/home/user/work-r/ctrl/',RY0='296',RX0='0')
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from tess_fit import *
from scipy.optimize import curve_fit
R='/home/user/tess-moving-objects/review/s2/'; o=json.load(open(R+('control_orbit.json' if which=='ctrl' else 'tess_orbit_robust14.json'))); p=np.array(o['p'])
ra,dec,_=path(p); xy=pix(ra,dec); sel=np.zeros(len(btjd),bool)
for i,s in enumerate(segments(14)):
    if i not in o['left_out']: sel|=s
img,err=stack(xy,sel); g=np.arange(-7,8.); yy,xx=np.meshgrid(g,g,indexing='ij')
v=np.polyfit(btjd[sel],xy[sel],1)[0]; th=np.arctan2(v[1],v[0])
def f(X,A,x0,y0,sa,sc):
    u=(X[0]-x0)*np.cos(th)+(X[1]-y0)*np.sin(th); w=-(X[0]-x0)*np.sin(th)+(X[1]-y0)*np.cos(th); return A*np.exp(-u*u/2/sa**2-w*w/2/sc**2)
q,c=curve_fit(f,(xx.ravel(),yy.ravel()),img.ravel(),[img.max(),0,0,.9,.9],sigma=err.ravel(),absolute_sigma=True); e=np.sqrt(np.diag(c))
print(which,': frames %d, amplitude %.4f+-%.4f e/s, centre %+.2f %+.2f px, sigma along the motion %.3f+-%.3f px, across %.3f+-%.3f px, flux %.3f e/s'%(sel.sum(),q[0],e[0],q[1],q[2],abs(q[3]),e[3],abs(q[4]),e[4],2*np.pi*q[0]*abs(q[3]*q[4])))

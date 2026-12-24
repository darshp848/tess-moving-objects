"""Orbits for a Sector 44 test of the S2 source: my S2 TESS segments (all six numbers free) with the lead's published elements
a 8.80 +- 0.05, e 0.178, i 12.44 as a prior (their state vector is not in the repository). A ladder in a spans the along-track error."""
import sys,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from tess_fit import *
from scipy.optimize import least_squares
R='/home/user/tess-moving-objects/review/s2/'; o=json.load(open(R+'tess_orbit_robust14.json')); p0=np.array(o['p']); NS=14
ra,dec,_=path(p0); xy=pix(ra,dec); tgt=xy.copy(); wt=np.zeros(len(xy))
for i,s in enumerate(segments(NS)):
    if i in o['left_out']: continue
    img,err=stack(xy,s); r=gfit(img,err); tgt[s]+=[r[0][1],r[0][2]]; wt[s]=1/np.hypot(max(r[1][1],.05),max(r[1][2],.05))/np.sqrt(s.sum())
sub=np.where(wt>0)[0][::6]; sc=np.array([1e-4,1e-4,.05,1e-5,1e-5,1e-4]); GM=eph.GMS['10']; eps=np.radians(23.4392911)
def elements(p):
    s,ep=state(p); h=S.b['10'](ep); r=s[:3]-h[:3]; v=s[3:]-h[3:]; R_=np.linalg.norm(r); a=1/(2/R_-v@v/GM); hv=np.cross(r,v); e=np.linalg.norm(np.cross(v,hv)/GM-r/R_)
    pole=np.array([0,-np.sin(eps),np.cos(eps)]); inc=np.degrees(np.arccos(hv@pole/np.linalg.norm(hv))); return a,e,inc,R_
def fit(a_fix,p):
    def f(q):
        pp=p.copy(); pp+=q*sc; ra,dec,_=path(pp,t=tsc[sub],Robs=Rt[sub]); x=np.array([W[i].all_world2pix([[a,b]],0,tolerance=1e-6)[0] for i,a,b in zip(sub,ra,dec)])
        a,e,inc,_=elements(pp); return np.r_[((x-tgt[sub])*wt[sub,None]*np.sqrt(6)).ravel(),(a-a_fix)/0.003,(e-0.178)/0.01,(inc-12.44)/0.05]
    o=least_squares(f,np.zeros(6),x_scale=1.,max_nfev=60); return p+o.x*sc,float((o.fun[:-3]**2).sum()),o.fun[-3:]
out=[]; p=p0.copy(); p[5]=-0.0005
for a_fix in [8.80]+list(np.round(np.arange(8.81,8.96,0.01),2)):
    p,c2,pr=fit(a_fix,p if a_fix>8.80 else p0); a,e,inc,rh=elements(p); out.append(dict(a=a_fix,p=list(p),chi2=c2,el=[a,e,inc,rh])); print('a %.2f: track chi2 %.1f, a %.3f e %.3f i %.2f r %.2f, d %.2f vr %.5f, prior pulls %s'%(a_fix,c2,a,e,inc,rh,p[2],p[5],np.round(pr,1)),flush=True)
    if a_fix==8.80: pc=p.copy()
p=pc
for a_fix in list(np.round(np.arange(8.79,8.64,-0.01),2)):
    p,c2,pr=fit(a_fix,p); a,e,inc,rh=elements(p); out.append(dict(a=a_fix,p=list(p),chi2=c2,el=[a,e,inc,rh])); print('a %.2f: track chi2 %.1f, a %.3f e %.3f i %.2f r %.2f, d %.2f vr %.5f'%(a_fix,c2,a,e,inc,rh,p[2],p[5]),flush=True)
json.dump(dict(T0=T0,orbits=sorted(out,key=lambda x:x['a'])),open(R+'s44_orbits.json','w'),indent=1)

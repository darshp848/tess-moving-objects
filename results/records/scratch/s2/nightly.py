from trail import *
import io,contextlib
k=kern(15,2,62)
print('night, n, S/N of streak filter at (2,0) and max within 6"; rms of the same filter elsewhere scaled to 1')
res_=[]
for d in np.unique(np.round(day)):
    s=np.round(day)==d; P,Q=A[s].sum(0),C_[s].sum(0); g=Q>.3*np.median(Q[Q>0]); w=np.where(g,Q,0); med=np.median((P/np.maximum(Q,1e-9))[g]); m=fc(P-med*w,k,'same')/np.sqrt(np.maximum(fc(w,k*k,'same'),1e-9)); sd=1.4826*np.median(abs(m[in_]-np.median(m[in_]))); m=(m-np.median(m[in_]))/sd
    f=(fc(P-med*w,k,'same')/np.maximum(fc(w,k*k,'same'),1e-9))*k.sum(); fl=f[100,102]; ef=abs(fl/m[100,102]) if m[100,102] else 0
    c=np.hypot(xx,yy)<6; far=in_&(np.hypot(xx,yy)>35); print('%4d %2d  %.1f  %.1f  far max %.1f  flux %.1f +- %.1f'%(d,s.sum(),m[100,102],m[c].max(),m[far].max(),fl,ef)); res_.append((fl,ef))
r=np.array(res_); w=1/r[:,1]**2; F=(r[:,0]*w).sum()/w.sum(); print('mean flux %.1f +- %.1f, r %.2f; chi2 of constant flux %.1f for %d nights'%(F,w.sum()**-.5,25-2.5*np.log10(F),(((r[:,0]-F)/r[:,1])**2).sum(),len(r)))
from orb import *
x=np.load('x0.npy')
for d in (-60,-40,-20,-10,0,10,20,40,60,90,397):
    m=J0-2400000.5+d; O=orbits(x[None],J0+d-5,J0+d+5); jd,ob=obs(m,'geo'); X=O.at(jd)[:,0]; V=(O.at(jd+.5)[:,0]-O.at(jd-.5)[:,0]); s,sv=known.sun_state(jd); D=X-ob; D0=D/np.linalg.norm(D); e=np.cross([0,0,1.],D0); e/=np.linalg.norm(e); q=np.cross(D0,e); f=lambda v:(np.degrees(np.arctan2(v@e,v@q))%360).round(1); h=X-s[0]; print(d,'antisolar PA',f(h),'minus velocity PA',f(-(V-sv[0])),'phase %.1f'%np.degrees(np.arccos(h@D/np.linalg.norm(h)/np.linalg.norm(D))),'delta %.2f r %.2f'%(np.linalg.norm(D),np.linalg.norm(h)))

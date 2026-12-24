"""Rough places of numbered asteroids in the chosen exposures from the cached orbit file (Sun and planets, 2 day steps), used where
JPL's field service did not answer. Horizons gives the final place, magnitude and error for each one that is used."""
import numpy as np,json,os,time,re; from numba import njit; from jplephem.spk import SPK
K='/home/user/tess_cache/known/'; z=np.load(K+'orbits.npz'); nm=z['name']; de=z['desig']; jd=z['jd']; t0=np.median(jd[-1000:]); u,c=np.unique(jd,return_counts=True); ep=u[c.argmax()]
num=np.array([bool(re.match(r'^\d+$',n.split(' ')[0].strip('()'))) and len(n.split(' ')[0])>4 for n in nm]) if True else 0
print(ep,c.max(),num.sum(),nm[num][:3],de[num][:3],nm[num][-3:],de[num][-3:],flush=True)
s=num&(jd==ep); P=z['P'][:,s].copy(); V=z['V'][:,s].copy(); H=z['H'][s]; G=z['G'][s]; N=nm[s]; print(s.sum())
S=SPK.open(K+'de440s.bsp'); AU=149597870.7; GMS=0.01720209894846**2; M=GMS/np.array([1.,6023657.9,408523.72,328900.56,3098703.6,1047.348625,3497.9018,22902.944,19412.26]); B=lambda t:np.array([S[0,i].compute(t)/AU for i in(10,1,2,3,4,5,6,7,8)])
@njit(fastmath=True)
def kick(P,V,B,M,h):
    for i in range(P.shape[1]):
        x,y,w=P[0,i],P[1,i],P[2,i]; a=b=c=0.
        for k in range(B.shape[0]):
            dx=B[k,0]-x; dy=B[k,1]-y; dz=B[k,2]-w; r2=dx*dx+dy*dy+dz*dz+1e-7; f=M[k]/(r2*np.sqrt(r2)); a+=f*dx; b+=f*dy; c+=f*dz
        V[0,i]+=h*a; V[1,i]+=h*b; V[2,i]+=h*c
E=sorted(json.load(open('exp.json')),key=lambda e:-e['mjdobs']); t=ep; T0=time.time(); print('check: heliocentric?',np.median(np.hypot(*P[:2])))
def rows(e,P,V,t):
    et=S[0,3].compute(t)/AU+S[3,399].compute(t)/AU; d=P-et[:,None]; D=np.sqrt((d**2).sum(0)); d=d-V*D/173.144632674; D=np.sqrt((d**2).sum(0)); ra=np.degrees(np.arctan2(d[1],d[0]))%360; dc=np.degrees(np.arcsin(d[2]/D)); k=(abs((ra-e['ra']+180)%360-180)*np.cos(np.radians(e['dec']))<1.1)&(abs(dc-e['dec'])<1.0)
    sun=S[0,10].compute(t)/AU; R=P-sun[:,None]; r=np.sqrt((R**2).sum(0)); ca=np.clip((R*d).sum(0)/r/D,-1,1); al=np.arccos(ca); f=lambda A,Bb:np.exp(-A*np.tan(al/2)**Bb); m=H+5*np.log10(r*D)-2.5*np.log10((1-G)*f(3.33,.63)+G*f(1.87,1.22)); k&=(m>20.5)&(m<23.2); o=[]
    for i in np.where(k)[0]:
        h=ra[i]/15; a=abs(dc[i]); q=lambda v:'%02d:%02d:%05.2f'%(int(v),int(v*60)%60,(v*3600)%60); o.append([str(N[i]),q(h),('-' if dc[i]<0 else '+')+q(a).replace(':',' '),'','','','%.2f'%m[i]])
    return o
for e in E:
    te=2400000.5+e['mjdobs']+70/86400; n=max(1,int(np.ceil((t-te)/2.))); h=-(t-te)/n
    for _ in range(n): P+=V*h/2; kick(P,V,B(t+h/2),M,h); P+=V*h/2; t+=h
    o=rows(e,P,V,t); fn=f"id_local/{e['exp']}.json"; json.dump(dict(fields='local',rows=o),open(fn,'w')); print(e['exp'],len(o),round(time.time()-T0),flush=True)
print('DONE')

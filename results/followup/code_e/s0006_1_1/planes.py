"""Known distant objects that could be the S6 1-1 peak with an error along the orbit: near on the sky in Dec 2018, same distance, same orbit plane as some orbit of the cloud."""
import numpy as np, json, cloud as c
S,h=c.load('m1',n=4000); X=S['helio']; N=np.cross(X[:,:3],X[:,3:]); N/=np.linalg.norm(N,axis=1)[:,None]; r0=S['el']['r']; t=S['jd'].mean(); u0=X[:,:3].mean(0); u0/=np.linalg.norm(u0)
z=np.load('/root/work/kd/objects.npz'); D=np.load('/root/work/kd/states.npy',mmap_mode='r'); d=np.flatnonzero((z['a']>5.5)|(z['a']<0)); k=int(np.argmin(abs(z['tj']-t))); Y=np.array(D[k][d],float); dt=t-z['tj'][k]; p=Y[:,:3]+Y[:,3:]*dt; r=np.linalg.norm(p,axis=1); sep=np.degrees(np.arccos(np.clip(p@u0/r,-1,1))); M=np.cross(Y[:,:3],Y[:,3:]); M/=np.linalg.norm(M,axis=1)[:,None]
from search import orbit
e=orbit.elements(Y[:,:3],Y[:,3:]); out=[]
for j in np.flatnonzero((sep<25)&(r>9)&(r<20)):
    a=np.degrees(np.arccos(np.clip(N@M[j],-1,1))); q=a+20*np.maximum(abs(np.log(r0/r[j]))-.12,0); i=q.argmin()
    if q[i]<3: out.append((round(float(q[i]),2),str(z['name'][d[j]]),'sep %.1f deg r %.1f'%(sep[j],r[j]),{x:round(float(e[x][j]),2) for x in('a','e','i','node','peri')},'H %.1f'%z['H'][d[j]],'U',str(z['U'][d[j]]),str(z['arc'][d[j]]),'cloud r %.1f i %.1f node %.1f'%(r0[i],S['el']['i'][i],S['el']['node'][i])))
print(len(d)); [print(x) for x in sorted(out)[:25]]
R=json.load(open('/root/work/kd/supp.json')); n0=np.c_[S['el']['i'],S['el']['node']]; print('reported orbits with a plane within 1.5 deg:')
for x in R:
    if x['i'] is None or x['node'] is None: continue
    I,O=np.radians(x['i']),np.radians(x['node']); m=np.array([np.sin(O)*np.sin(I),-np.cos(O)*np.sin(I),np.cos(I)]); i_,o_=np.radians(n0.T); a=np.degrees(np.arccos(np.clip(np.c_[np.sin(o_)*np.sin(i_),-np.cos(o_)*np.sin(i_),np.cos(i_)]@m,-1,1))).min()
    if a<1.5 and x['a']*(1-(x['e'] or 0))<17: print('  %.2f'%a,x)
print({k:c.pc(S['el'][k]) for k in('i','node','r')})

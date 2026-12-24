from pr3 import *
f=load('g2'); S=orbit.pack(f['fr'],draws(f,200),np.zeros(1)); O=orbit.Orbits(S['bary'],S['jd'],2456100,2461690,h=4.); geo=lambda j:known.eph()[0,3].compute(j)/known.AU+known.eph()[3,399].compute(j)/known.AU
i=np.load('/root/work/kd/itf.npz'); print('ITF keys',{k:i[k].shape for k in i.files})
z=np.load('/root/work/kd/objects.npz'); Dm=np.load('/root/work/kd/states.npy',mmap_mode='r'); d=np.flatnonzero((z['a']>5.5)|(z['a']<0)); print('objects with a>5.5 or e>=1',len(d))
for t in (2458610,2459320,2460050,2460780,2461100,2461200,2461300):
    ob=geo(t); v,dl,r=O.seen(t,ob); ra,de=known.unit2sky(v); cd=np.cos(np.radians(de[0])); n=int(np.argmin(abs(z['tj']-t))); Y=np.array(Dm[n][d],float); dt=t-z['tj'][n]; q=Y[:,:3]+Y[:,3:]*dt-orbit.GM*Y[:,:3]/np.linalg.norm(Y[:,:3],axis=1)[:,None]**3*dt**2/2; w=q+known.sun_state(t)[0][0]-ob; w=w-Y[:,3:]*(np.linalg.norm(w,axis=1)/orbit.C)[:,None]; R,E_=known.unit2sky((w/np.linalg.norm(w,axis=1)[:,None]).T); s=np.hypot(((R-ra[0]+180)%360-180)*cd,E_-de[0]); rr=np.linalg.norm(q,axis=1); j=np.argsort(s)[:300]; j=[k for k in j if abs(rr[k]/r[0]-1)<.35][:3]
    print('JD',t,'RA %.3f Dec %.3f r %.1f'%(ra[0],de[0],r[0]),[(str(z['name'][d[k]]),'%.2f deg'%s[k],'r %.1f'%rr[k],'a %.1f e %.2f'%(z['a'][d[k]],z['e'][d[k]]),str(z['arc'][d[k]])) for k in j],flush=True)

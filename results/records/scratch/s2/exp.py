from rule2 import *
o=setup(-16.5,16.5,145); t,p,q,c,DX,DY=run(o,145,f); k=t.argmax(); amp=p[k]/q[k]; print('main S/N %.2f controls max %.2f amp %.3f'%(t[k],np.nanmax(c),amp),'median q',np.median(q)); wk=np.exp(np.maximum(t,0)**2/2-t.max()**2/2); print('orbits eff',wk.sum()**2/(wk**2).sum())
for nm,lo,hi,half in (('A',-46,-16.5,200),('B',16.5,34,280)):
    o=setup(lo,hi,half); p,q=run(o,half,f,False)[1:3]; print(nm,'expected S/N for the same brightness %.1f'%(amp*np.sqrt(np.median(q))))

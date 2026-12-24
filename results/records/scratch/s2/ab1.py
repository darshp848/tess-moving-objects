from rule2 import *
f=np.load('post1.npy')[:1500]
for nm,lo,hi,half in (('A',-46,-16.5,200),('A2',-32,-16.5,200),('B',16.5,34,280),('C',55,69,290)):
    o=setup(lo,hi,half); t,p,q,c,DX,DY=run(o,half,f); k=t.argmax(); print(nm,'S/N %.2f amp %.2f controls max %.2f; expected %.1f'%(t[k],p[k]/q[k],np.nanmax(c),.36*np.sqrt(np.median(q))),[ (round(r[0]['day'],1),round(float(p_/np.sqrt(q_)),1)) for r,p_,q_ in zip(o,[z[3][int(np.rint(DY[i,k]+half)),int(np.rint(DX[i,k]+half))] for i,z in enumerate(o)],[z[4][int(np.rint(DY[i,k]+half)),int(np.rint(DX[i,k]+half))]+1e-9 for i,z in enumerate(o)])],flush=True)

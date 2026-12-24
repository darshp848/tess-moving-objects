import sys,json,numpy as np;sys.path.insert(0, '.')
from search import inject,cuts
d,mode=sys.argv[1:3]
I=json.load(open(f'{d}/inj_{mode}.json'));P=json.load(open(f'{d}/peaks_{mode}_inj_fwd.json'))
print(len(P),'tiles',len(I))
V=np.array([o['V'] for o in I]);fr=np.array([o['frac'] for o in I]);R=np.array([o['rate'] for o in I])
a=inject.match(I,P,mode,0.); b=inject.match(I,P,mode,0.,need=lambda h,v:cuts.good(h))
print('V bin   n  | any peak  z>6.5 z>7 z>7.5 z>8 | with cuts 7, 7.5 | median z')
for lo in np.arange(18.5,23,.25):
  k=(V>=lo)&(V<lo+.25)&(fr>.7)
  if k.any(): print(f'{lo:.2f} {k.sum():3d} |',*[f'{(a[k]>t).mean():.2f}' for t in (0,6.5,7,7.5,8)],'|',*[f'{(b[k]>t).mean():.2f}' for t in (7,7.5)],'|',round(float(np.median(a[k])),1))
k=(V<21.25)&(fr>.7)&(b<7.5); print('bright missed',[(round(I[i]['x']),round(I[i]['y']),round(V[i],2),round(R[i],1),round(float(a[i]),1)) for i in np.where(k)[0]])

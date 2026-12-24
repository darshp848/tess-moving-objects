from fit6 import *; import json
z=np.load(orb.W+'fit_all0.npz'); I=[('c4d_180921_083548',58382.35872)]+[(o['image'],o['mjd']) for o in json.load(open(orb.W+'vw_57970.json'))]+[(o['image'],o['mjd']) for o in json.load(open(orb.W+'vw_57240.json'))]
for (k,m),o in zip(I,pr(z['p'],z['C'],[i[1] for i in I])): v=o[2]; print(' ',k,'%.5f'%m,'%.5f %.5f'%o[:2],'cov %.2f %.2f %.2f'%(v[0,0],v[0,1],v[1,1]),'sd %.1f %.1f'%(v[0,0]**.5,v[1,1]**.5))

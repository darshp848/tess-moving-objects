"""Rule C1: two CFHT u frames, December 2020."""
from frame import *
W=sys.argv[1]; of=R+'n1_orbit2.json'; res={}
for i in ('2570633','2570780'):
    h=fits.open(f'{W}/cfht/{i}.fits')[0].header; mj=h['MJD-OBS']+h['EXPTIME']/2/86400; p,c=predicted(of,mj,'cfht'); r,im=test(f'{W}/cfht/{i}.fits',p,c,mj,W); res[i]=dict(mjd_mid=mj,pred=[round(v,5) for v in p],**r); print(i,json.dumps(res[i]))
    if im: np.savez(f'{W}/c1_{i}.npz',**im)
json.dump(res,open(W+'/c1.json','w'))

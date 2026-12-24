"""Same source in two exposures of one night with the predicted shift (0.4 arcsec per axis): in the region, and on the whole chips (chance)."""
import json,sys; from orb import *
X=np.load(D+'out/cloud2.npz')['X'][:200]
for a,b in (sys.argv[1:3],) if len(sys.argv)>2 else (('c4d_170912_014009','c4d_170912_015544'),('c4d_170923_000316','c4d_170923_005413'),('c4d_171017_020508','c4d_171017_020708')):
    try: A,B=[json.load(open(D+f'out/dl_{q}.json')) for q in (a,b)]
    except FileNotFoundError: continue
    r,d=sky(X,[A['q']['mjd'],B['q']['mjd']]); cd=np.cos(np.radians(d[0,0])); dE=np.median(r[:,1]-r[:,0])*cd*3600; dN=np.median(d[:,1]-d[:,0])*3600; sE,sN=np.std(r[:,1]-r[:,0])*cd*3600,np.std(d[:,1]-d[:,0])*3600; print(a,b,'minutes %.1f'%((B['q']['mjd']-A['q']['mjd'])*1440),'predicted shift E %.2f N %.2f (sd %.3f %.3f)'%(dE,dN,sE,sN),'lists',len(A['cands']),len(B['cands']))
    for p in A['cands']:
        for q in B['cands']:
            e=(q['ra']-p['ra'])*cd*3600; n=(q['dec']-p['dec'])*3600
            if np.hypot(e-dE,n-dN)<1.5: print('   %s shift E %.2f N %.2f; A %.5f %.5f %s %.2f S/N %.0f w %.2f; B %s %.2f S/N %.0f w %.2f; chi2 %.1f others %s %s'%('REGION' if p['inside'] else 'outside',e,n,p['ra'],p['dec'],A['q']['band'],p['mag'],p['sn'],p['width'],B['q']['band'],q['mag'],q['sn'],q['width'],p['chi2'],p['others'],q['others']))

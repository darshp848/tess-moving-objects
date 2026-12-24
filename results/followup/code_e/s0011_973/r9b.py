from r7 import *
SE={'a17z':[t for t in T if t[0].startswith('c4d_1704') and t[2]=='z'],'a17rg':[t for t in T if t[0].startswith('c4d_1704') and t[2]!='z'],'j19z':[('c4d_190715_015718',58679.0820,'z'),('c4d_190715_015919',58679.0833,'z')],'a19z':[t for t in T if '190814' in t[0]],'j21g':[t for t in T if '210725_2335' in t[0]],'m21a':[('c4d_210301_075203',59274.32833,'i')],'m21b':[('c4d_210302_064519',59275.28211,'i')]}
L9=[tuple(x[:3]) for x in json.load(open(D11+'pr9.json')) if x[4]]
SE.update({'a14':[t for t in L9 if t[0].startswith('c4d_1403')],'b16':[t for t in L9 if t[0].startswith('c4d_160824')],'c16':[t for t in L9 if t[0].startswith('c4d_160825')]})
f=load(sys.argv[1])

import r7
for grp in (SE['b16'][:2],SE['b16'][2:],SE['c16']):
    r7.KEEP.clear(); NN=r7.night(f,grp,60); z=NN[0]
    for q,t in enumerate(TS): print('##',[g[0][4:] for g in grp],'filter',t,'S/N at (-0.7,-0.7) %.1f, best within 1.2 arcsec of the place %.1f'%(look(z[q],np.array([-.7]),np.array([-.7]),(0,0))[0],np.nanmax([look(z[q],np.array([a]),np.array([b]),(0,0))[0] for a in np.arange(-1.75,1.8,.35) for b in np.arange(-1.05,1.1,.35)])),flush=True)
    for K in r7.KEEP:
        if K[3] is None: continue
        zz=r7.filt(K[3][0],K[3][1],1.2); print('     ',K[0],K[1],'%.1f'%look(zz,np.array([-.7]),np.array([-.7]),(0,0))[0],flush=True)

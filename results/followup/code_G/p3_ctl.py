"""Control k4 (2022 OU15) through the same 2019 steps: NSC DR2 lists at E's predicted places, pairs that fit one orbit with the TESS track, then the fitted places against JPL Horizons.
p3_ctl.py get | link"""
import p3_env, sys, os, shutil, pickle, json, numpy as np
W = p3_env.W + 'ctl/'; os.makedirs(W, exist_ok=True)
if sys.argv[1] == 'get':
    from nsc import q
    shutil.copy('/root/work/fu13/k4.pkl', W + 'k4.pkl'); seen = set()
    for l in open('/root/work/fu13/pred.txt'):
        f = l.split(); k, im, ra, de = f[0], f[1], float(f[5]), float(f[7]); o = f'{W}obj_{k}_{im}.pkl'
        if k != 'k4' or os.path.exists(o) or im[:12] in seen: continue
        seen.add(im[:12])
        try: m = q(f"SELECT id,ra,dec,raerr,decerr,mjd,deltamjd,ndet,nphot,ndetg,ndetr,ndeti,ndetz,ndetvr,gmag,rmag,imag,zmag,vrmag,gerr,rerr,ierr,zerr,vrerr,fwhm,class_star,flags,asemi,bsemi FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},0.14)", tries=5)
        except Exception as e: print(im, 'failed', str(e)[:100], flush=True); continue
        pickle.dump(m, open(o, 'wb')); print(im, 'objects', len(m), flush=True)
else:
    import link_ground as l; l.D = W; rng = np.random.default_rng(1); N, o = l.run('k4'); c0 = []
    for _ in range(40): r, a = rng.uniform(80, 250), rng.uniform(0, 2 * np.pi); c0.append(len(l.run('k4', (r * np.cos(a), r * np.sin(a)), False)[1]))
    print('pairs', len(o), 'shifted: share with any %.2f' % np.mean(np.array(c0) > 0))
    json.dump([dict(im=x['im'], a=x['a'][:7], q=x['q'][:7], chi=x['chi'], r=x['r'], a_=x['a_'], e=x['e'], i=x['i']) for x in o], open(W + 'pairs.json', 'w'), default=str)

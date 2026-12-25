"""Opens images at places that were predicted and pushed before. predtest.py NO OBS.json IMAGES.json V KEY [KEY ...]  (KEY = part of the image name)
Region: 3 sigma of the orbit through TESS and OBS. Counts the same search at 100 moved places."""
import sys, os, json, numpy as np, cloud, orbfit, decam
no, obsf, imf, V = sys.argv[1:5]; V = float(V); W = os.environ['OPEN_WORK']; obs = [tuple([*o[:4], np.array(o[4]) if isinstance(o[4], list) else o[4]]) for o in json.load(open(obsf))]; C0 = cloud.Cloud(no, n=4000, span=80); f = orbfit.fit(C0, obs); L = json.load(open(imf)); res = []
for key in sys.argv[5:]:
    for e in [e for e in L if key in e['image']]:
        mid = e['mjd'] + e['exptime'] / 172800; p = orbfit.where(f, [mid], ['decam'], n=1500)[0]; RA, DE = p[4], p[5]
        for cn, ex, zp, sh in e['chips']:
            if sh < .02: continue
            try: C = decam.Chip(f'decam-{ex}-{cn}', zp - .13)
            except Exception as x: print(key, cn, 'failed', repr(x)[:80]); continue
            P, n = decam.refs_for(p[0], p[1], e['mjd'], e['filt'], 3); refs = []
            for q in P:
                try: refs.append(decam.Chip(q[0]))
                except Exception as x: print('  ref failed', q[0])
            S = [o for o in decam.sources(C, RA, DE, refs) if o['chi2'] <= 11.8]; b = e['filt']; G = [o for o in S if decam.good(o) and decam.free(o) and decam.bright(o, V, b)]
            rec = decam.plant(C, RA, DE, refs, V + decam.COL[b])[0].mean(); rng = np.random.default_rng(5); hit = tried = 0
            while tried < 100:
                d = rng.uniform(.5, 6) / 60; a = rng.uniform(0, 6.283); r2 = RA + d * np.cos(a) / np.cos(np.radians(p[1])); d2 = DE + d * np.sin(a); x, y = C.pix(r2[:1], d2[:1])[0]
                if not (20 < x < C.a.shape[1] - 20 and 20 < y < C.a.shape[0] - 20):
                    tried += .02; continue
                tried += 1; hit += any(o['chi2'] <= 11.8 and decam.good(o) and decam.free(o) and decam.bright(o, V, b) for o in decam.sources(C, r2, d2, refs))
            print(f"== {no} {e['image'][:24]} {b} {cn} mid {mid:.6f} place {p[0]:.6f} {p[1]:.6f} sigma {p[2]:.2f}x{p[3]:.2f} share {sh} lim5 {C.zp-2.5*np.log10(5*C.sd/C.flux1/C.exp):.2f} fwhm {C.fwhm:.2f} planted {rec:.2f} refs {len(refs)} moved places that pass {hit}/{int(tried)}")
            for o in sorted(S, key=lambda o: o['chi2']):
                o['dE'], o['dN'] = round((o['ra'] - p[0]) * np.cos(np.radians(p[1])) * 3600, 2), round((o['dec'] - p[1]) * 3600, 2); ok = o in G; (ok or (o['chi2'] < 4 and all(v < 4 for _, v in o['other']) and o['sn'] < 60)) and print('   ', 'PASS' if ok else 'no  ', {k: (round(v, 6) if isinstance(v, float) else v) for k, v in o.items() if k not in ('chip', 'x', 'y')})
                if ok: g = orbfit.fit(C0, obs + [(mid, o['ra'], o['dec'], .2, 'decam')], f['p']); print('      joint orbit chi2 %.1f p %.3f' % (g['chi'], g['prob']), g['el'], g['res'][-1]); res.append([mid, o['ra'], o['dec'], .2, 'decam', o['sn'], o['magpk'], b, e['image'][:20]])
json.dump(res, open(f'{W}/{no}_pred_{sys.argv[5]}.json', 'w'))

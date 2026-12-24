"""Fit the positions in obs.json (+ TESS), write the predicted places of the named images into the rules file, commit and push it,
and only then read the pixels and apply step 1. p2_next.py obs.json prev_fit.json IMAGE [IMAGE ...]
The order (prediction pushed, then pixels) is enforced here: if the push fails the pixels are not read."""
import sys, json, subprocess, time, numpy as np, p2_lib as L, p2_orb as O, p2_fit as Ft, p2_field as Fd
RULES = '/home/user/tess-moving-objects/results/followup/s0013_1_3_995_1995_rules_G.txt'; REPO = '/home/user/tess-moving-objects'
MSG = "\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T1ZLNBLE8wfQjTdHbxW3ku"
def sh(*a): return subprocess.run(a, cwd=REPO, capture_output=True, text=True)
def push(msg):
    sh('git', 'add', RULES); sh('git', 'commit', '-m', msg + MSG)
    for k in range(4):
        r = sh('git', 'push', '-q', 'origin', 'fable-followup-2')
        if r.returncode == 0: return True
        sh('git', 'pull', '-q', '--rebase', 'origin', 'fable-followup-2'); time.sleep(3)
    return False
def test(im, mj, a0, d0, C0, extra=.2):
    C = C0 + extra**2 * np.eye(2); w = np.sqrt(np.linalg.eigvalsh(C)); half = int(min(900, max(250, 6 * w[1] / L.PS + 150))); Ls = L.lst(a0, d0)
    if not any(L.same(i, im) for i in Ls): print('==', im, 'NOT in the viewer at this place (%d exposures listed there)' % len(Ls)); return None
    F = Fd.Field(im, a0, d0, half); I = F.I; pg = L.midmjd(F.me[1][0], F.me[1][1]); print('==', im, F.me[1], 'mid MJD page %.6f (used %.6f)' % (pg['mjd'], mj), 'exptime', pg['exptime'], 'star fwhm %.2f' % (I.sig * 2.355 * L.PS), 'cutout', I.shape, 'other nights', len(F.ot))
    out = []
    for nm, f in (('95% ellipse', 1.), ('doubled ellipse', 4.)):
        c = F.cands(C * f, every=True); ok = [x for x in c if x['ok']]; print('  %s (axes %.2f x %.2f): peaks S/N >= 5: %d; step-1 passes: %d' % (nm, w[1] * np.sqrt(f), w[0] * np.sqrt(f), len(c), len(ok)))
        for x in c: print('    E %.2f N %.2f chi2(1x) %.2f S/N %.1f other max %.1f of %d width %s fit S/N %s %s' % (x['dE'], x['dN'], x['chi2'] * f, x['sn'], x['other_max'], x['other_n'], x['fit'] and round(x['fit']['width_ratio'], 2), x['fit'] and round(x['fit']['sn'], 1), 'PASS' if x['ok'] else ''))
        rng = np.random.default_rng(3); n = k = t = 0; lim = (half - 30) * L.PS
        while n < 50 and t < 5000:
            t += 1; o = rng.uniform(-lim, lim, 2)
            if o @ np.linalg.inv(C * f) @ o < 30 or not F.covered(C * f, o, 5.99): continue
            n += 1; k += len(F.cands(C * f, o)) > 0
        print('    shifted places with a step-1 pass: %d of %d' % (k, n))
        if ok and not out: out = ok
        if ok: break
    at = I.at(a0, d0, 1.0); print('  S/N within 1 arcsec of the exact place:', at and round(at[0], 1), 'masked', at and at[1], '; depth proxy: smoothed-map noise %.2f counts' % I.nsm)
    import p2_meas
    for x in out:
        m = p2_meas.meas(im, x['ra'], x['dec']); print('    PASS source: RA %.6f Dec %.6f (Gaia tie %d stars, dE %.3f dN %.3f), err %.3f, fit S/N %.1f, flux %.0f, width %.2f, band %s' % (m['ra'], m['dec'], m['tie'][3], m['tie'][0], m['tie'][1], m['sig'], m['sn'], m['flux'], m['width_ratio'], m['band'])); x['meas'] = m
    return out
if __name__ == '__main__':
    g = json.load(open(sys.argv[1])); prev = json.load(open(sys.argv[2])); ims = sys.argv[3:]; T = {r['im']: dict(mjd=r['mjd'], filt=r['band']) for r in json.load(open(L.W + 'found5.json'))}; T.update({r['im']: r for r in json.load(open(L.W + 'list3.json'))})   # found5: name time + 45 s (90 s exposures), checked against the CCD page in test()
    F, y, ch, C = Ft.run(g, True, y0=np.array(prev['state'])); el = O.elements(y, Ft.T0); r = F.resid(y); json.dump(dict(state=y.tolist(), t0=Ft.T0, cov=C.tolist(), chi2=ch, el=el), open(sys.argv[1].replace('.json', '_fit.json'), 'w'))
    txt = '\n%s Fit to TESS + %d ground positions (%s): chi2 %.2f for %d numbers, a %.3f e %.4f i %.3f q %.2f r %.2f; largest ground residual %.3f arcsec.\n' % (time.strftime('%a %b %d %H:%M:%S UTC %Y', time.gmtime()), len(g), ', '.join(x[4][4:10] for x in g), ch, 2 * len(F.obs), el['a'], el['e'], el['i'], el['q'], el['r'], abs(r[:len(g)]).max())
    P = O.predict(F, y, C, [T[i]['mjd'] for i in ims]); txt += ' PREDICTIONS from this fit, written and pushed before the pixels of these images are read at these places (0.2 arcsec added; pass = step 1 in the 95% ellipse; second reading: axes doubled):\n'
    for i, (ra, de, V) in zip(ims, P):
        w = np.sqrt(np.linalg.eigvalsh(V)); txt += '  %s %s mid MJD %.5f  RA %.6f Dec %.6f  1 sigma E %.2f N %.2f corr %.2f (axes %.2f x %.2f arcsec)\n' % (i, T[i]['filt'], T[i]['mjd'], ra, de, np.sqrt(V[0, 0]), np.sqrt(V[1, 1]), V[0, 1] / np.sqrt(V[0, 0] * V[1, 1]), w[1], w[0])
    print(txt, flush=True); open(RULES, 'a').write(txt)
    if not push('Session G p2: predictions before pixels (%s)' % ' '.join(ims)): print('PUSH FAILED: pixels not read'); sys.exit(1)
    print('pushed', sh('git', 'log', '--oneline', '-1').stdout.strip(), flush=True); res = {}
    for i, (ra, de, V) in zip(ims, P):
        try: o = test(i, T[i]['mjd'], ra, de, V)
        except Exception as e: print('==', i, 'ERROR', repr(e)[:200]); o = None
        res[i] = None if o is None else [dict(mjd=x['meas']['mjd'], ra=float(x['meas']['ra']), dec=float(x['meas']['dec']), sn=float(x['meas']['sn']), flux=float(x['meas']['flux']), band=x['meas']['band'], dE=x['dE'], dN=x['dN'], chi2=x['chi2']) for x in o]
        sys.stdout.flush()
    json.dump(res, open(sys.argv[1].replace('.json', '_next_%s.json' % ims[0][4:10]), 'w'))

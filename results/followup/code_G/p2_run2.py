"""June 6 g in the wider region (chi2 < 13.8) and the fields for the chance rate. Saves the two Field objects' candidate tables."""
import sys, pickle, numpy as np, p2_lib as L, p2_field as Fd
S, im = pickle.load(open('/root/work/fu13/p2.pkl', 'rb')); out = {}
for name, lim in (('c4d_190606_084903', 13.8), ('c4d_190623_085732', 5.99)):
    i, mj, b, (ra, de) = [x for x in im if x[0][:17] == name][0]; a0, d0 = np.median(ra), np.median(de); C = np.cov(np.array([(ra - a0) * np.cos(np.radians(d0)), de - d0]) * 3600) + 4 * np.eye(2)
    F = Fd.Field(name, a0, d0, 1150); print(name, b, 'ccd', F.me, 'cutout', F.I.shape, 'other nights', len(F.ot), 'peaks', len(F.pk[0]), flush=True)
    c = F.cands(C, lim=lim, every=True); print('  peaks in region: %d, step-1 passes: %d' % (len(c), sum(x['ok'] for x in c)))
    for x in sorted(c, key=lambda x: x['chi2']):
        if x['ok'] or (x['other_n'] >= 2 and x['other_max'] < 3.5): print('    E %.1f N %.1f chi2 %.2f S/N %.1f other max %.1f of %d width ratio %s fit S/N %s %s' % (x['dE'], x['dN'], x['chi2'], x['sn'], x['other_max'], x['other_n'], x['fit'] and round(x['fit']['width_ratio'], 2), x['fit'] and round(x['fit']['sn'], 1), 'PASS' if x['ok'] else ''))
    for x in c:
        if x['ok']:
            I = L.Img(F.me[1][0], F.me[1][1], x['ra'], x['dec'], 500); f = I.fit(*[float(v) for v in (np.array(I.w.all_world2pix(x['ra'], x['dec'], 0)) - [I.x0, I.y0])]); t = L.tie(I, x['ra'], x['dec'], L.epoch_year(mj), rad=.04)
            print('    PASS: WCS RA %.6f Dec %.6f centroid err %.3f; Gaia tie dE %.3f dN %.3f scatter %.3f stars %d -> RA %.6f Dec %.6f flux %.0f' % (f['ra'], f['dec'], np.hypot(f['ex'], f['ey']) * L.PS / 1.414, *t, f['ra'] + t[0] / 3600 / np.cos(np.radians(d0)), f['dec'] + t[1] / 3600, f['flux']), flush=True)
    # control offsets
    rng = np.random.default_rng(7); offs = []
    out[name] = dict(a0=a0, d0=d0, C=C, lim=lim, cand=c, F=None); out[name]['field'] = F
pickle.dump({k: {a: v[a] for a in ('a0', 'd0', 'C', 'lim', 'cand')} for k, v in out.items()}, open(L.W + 'run2.pkl', 'wb'))
# shifted centres: same offset in both images
rng = np.random.default_rng(11); res = []; tried = 0
while len(res) < 40 and tried < 400:
    tried += 1; r, a = rng.uniform(80, 250), rng.uniform(0, 2 * np.pi); off = (r * np.cos(a), r * np.sin(a))
    if not all(v['field'].covered(v['C'], off, v['lim']) for v in out.values()): continue
    res.append(dict(off=off, **{k: v['field'].cands(v['C'], off, v['lim']) for k, v in out.items()}))
print('offsets tried %d, used %d' % (tried, len(res))); print('  step-1 passes per offset, June 6 (wide):', [len(r['c4d_190606_084903']) for r in res]); print('  step-1 passes per offset, June 23:', [len(r['c4d_190623_085732']) for r in res])
pickle.dump(res, open(L.W + 'run2_ctl.pkl', 'wb'))

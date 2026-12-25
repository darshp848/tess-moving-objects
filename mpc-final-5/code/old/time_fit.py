"""Mean time offset from time_measure.py. time_fit.py OUT.json FIG.png RATE_ARCSEC_PER_S RUN1.json RUN2.json"""
import sys, json, numpy as np; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = {}; rate = float(sys.argv[3]); fig, ax = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True); allz = []
for a, f in zip(ax, sys.argv[4:]):
    R = json.load(open(f)); n0 = len(R); K = [r for r in R if 'error' not in r and r['sn'] > 10 and r['ratio'] < 1.4 and .75 < r['width'] < 1.35 and r['nearest_gaia_arcsec'] > 3 and abs(r['mag'] - r['V']) < 1.5 and np.hypot(*r['offset_EN']) < 1.5 and r['jpl_3sigma'][0] is not None]; run = K[0]['frame'][:4]; o = dict(measured=n0, used=len(K), dropped=[(r['num'], r['frame'], r.get('error') or 'S/N %.0f ratio %.2f width %.2f star %.1f mag %.1f V %.1f off %.2f' % (r['sn'], r['ratio'], r['width'], r['nearest_gaia_arcsec'], r['mag'], r['V'] or 0, np.hypot(*r['offset_EN']))) for r in R if r not in K])
    def mean(L, key='along'):
        """weighted mean in seconds; r and g of one asteroid share the JPL error, so they are averaged first"""
        by = {}; [by.setdefault(r['num'], []).append(r) for r in L]; t, s = [], []
        for v in by.values():
            u = np.array([r[key] / r['rate_arcsec_per_s'] for r in v]); V = np.mean([r['rate_arcsec_per_s'] for r in v]); c = np.hypot([r['rms'][0] for r in v], .02).mean() / np.sqrt(len(v)); j = max(v[0]['jpl_3sigma']) / 3; t.append(u.mean()); s.append(np.hypot(np.hypot(c, j), .02) / V)
        t, s = np.array(t), np.array(s); k = np.ones(len(t), bool)
        for _ in range(4): w = 1 / s[k]**2; m = (t[k] * w).sum() / w.sum(); ex = max(1, np.sqrt((((t[k] - m) / s[k])**2).sum() / max(k.sum() - 1, 1))); k = abs(t - m) < 4 * s * ex
        return dict(asteroids=int(k.sum()), mean_s=float(m), error_s=float(ex / np.sqrt(w.sum())), scatter_s=float(np.std(t[k], ddof=1)), median_s=float(np.median(t)), chi2=float((((t[k] - m) / s[k])**2).sum()), clipped=int((~k).sum()))
    o['all'] = mean(K); o['r'] = mean([r for r in K if r['frame'][-1] == 'r']); o['g'] = mean([r for r in K if r['frame'][-1] == 'g']); o['across_as_seconds'] = mean(K, 'across'); good = [r for r in K if max(r['jpl_3sigma']) < .1]; o['jpl_error_below_0p1_arcsec'] = mean(good) if len({r['num'] for r in good}) > 2 else None
    x = {r['num']: {} for r in K}; [x[r['num']].update({r['frame'][-1]: r}) for r in K]; d = np.array([v['g']['seconds'] - v['r']['seconds'] for v in x.values() if len(v) > 1]); o['g_minus_r_s'] = [float(np.median(d)), float(np.std(d) / np.sqrt(len(d))), len(d)]
    o['offset_EN_mean_arcsec'] = np.median([r['offset_EN'] for r in K], 0).tolist(); half = [r for r in K if r['y'] < 744], [r for r in K if r['y'] >= 744]; o['lower_upper_half_of_frame'] = [mean(h)['mean_s'] if len(h) > 2 else None for h in half]
    e = o['all']; o['A36_arcsec'] = [e['mean_s'] * rate, e['error_s'] * rate]; out[run] = o; print(run, json.dumps(o, indent=0).replace('\n', ' '))
    for b, c in (('r', 'tab:red'), ('g', 'tab:green')): q = [r for r in K if r['frame'][-1] == b]; a.errorbar([r['V'] for r in q], [r['seconds'] for r in q], [np.hypot(np.hypot(r['rms'][0], .02), max(r['jpl_3sigma']) / 3) / r['rate_arcsec_per_s'] for r in q], fmt='o', ms=4, color=c, lw=1, label=b)
    a.axhline(0, color='k', lw=.8); a.axhspan(e['mean_s'] - e['error_s'], e['mean_s'] + e['error_s'], color='tab:blue', alpha=.3); a.axhline(27, ls=':', color='gray'); a.axhline(-27, ls=':', color='gray'); a.set_title(f"run {run}: {e['asteroids']} asteroids, {e['mean_s']:+.1f} ± {e['error_s']:.1f} s", fontsize=10); a.set_xlabel('V (JPL)'); a.legend(fontsize=8)
ax[0].set_ylabel('time offset along track, seconds'); fig.tight_layout(); fig.savefig(sys.argv[2], dpi=90)
W = [(out[r]['all']['mean_s'], out[r]['all']['error_s']) for r in out]; w = np.array([1 / e**2 for _, e in W]); m = float((np.array([a for a, _ in W]) * w).sum() / w.sum()); out['both_runs'] = dict(mean_s=m, error_s=float(1 / np.sqrt(w.sum())), A36_arcsec=[m * rate, float(rate / np.sqrt(w.sum()))]); print(out['both_runs']); json.dump(out, open(sys.argv[1], 'w'), indent=1)

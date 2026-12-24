"""Test 1 of RULES-LINKS-ZTF for every link that is ready. batch_test.py UNTIL_HHMM LINK..."""
import sys, json, time, datetime as dt, numpy as np, ztf, core
end = sys.argv[1]; todo = sys.argv[2:]
while todo and dt.datetime.utcnow().strftime('%H%M') < end:
    g = next((g for g in todo if (ztf.W / f'{g}_ready.json').exists()), None)
    if g is None: time.sleep(5); todo = [g for g in todo if not ((ztf.W / f'{g}_2_list.json').exists() and max(len(json.load(open(ztf.W / f'{g}_{s}_list.json'))['rows']) for s in (1, 2)) < 15)]; continue
    todo.remove(g); r = json.load(open(ztf.W / f'{g}_ready.json')); s = r['season']; C = ztf.cloud(g); D = ztf.loadcut(g, s)
    if D['bad'].get('missing') or len(D['rows']) < 15: print(g, 'not tested', D['bad'], len(D['rows']), flush=True); continue
    T = ztf.tracks(C, C['P'], D); z, bt = ztf.search(T, D['psi'], D['phi'], 0., 0., True, 99991); sh = ztf.shifted(T, D['psi'], D['phi'], ztf.shifts(2000, 11), True); a, b = ztf.sums(bt[None], D['psi'], D['phi'])
    o = dict(link=g, season=s, images=len(D['rows']), kept_in_lists=r['n'], sn=round(float(z), 2), shifted_median=round(float(np.median(sh)), 2), shifted_max=round(float(sh.max()), 2), as_good=int((sh >= z).sum()), of=2000, expected_sn_r22_5=round(float(10**(.4 * 2.5) * np.sqrt(b[0])), 1), mag_r=round(float(25 - 2.5 * np.log10(max(a[0] / b[0], 1e-6))), 2), spread_arcsec=np.ptp(T, 0).max(0).round().tolist()); o['passes'] = bool(z >= 7 and o['as_good'] < 10); o['verdict'] = 'pass of test 1' if o['passes'] else 'not seen' if o['expected_sn_r22_5'] >= 8 else 'no decision'; print(json.dumps(o), flush=True); json.dump(o, open(ztf.W / f'{g}_link1.json', 'w'))

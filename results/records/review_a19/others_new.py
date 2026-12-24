"""Outside reviewer A19: the two new places (12 Mar 2018 r, 26 Jan 2019 z; my measured places from extra_named.json) on other nights. Uses cut.one."""
import json, cut
X = {r['image']: r for r in json.load(open('extra_named.json')) if r.get('status') == 'ok'}
out = [cut.one((n, X[n]['ra'], X[n]['dec'], X[n]['filt'])) for n in ('c4d_180312_062843', 'c4d_190126_080828')]
json.dump(out, open('others_new.json', 'w'), indent=1)
for r in out: print(r['image'], 'SN %.1f' % r['sn'], 'others:', [(o.get('image'), o.get('filt'), o.get('exptime'), round(o.get('sn_at_place') or 0, 1), round(o.get('sn') or 0, 1), o.get('depth5') and round(o['depth5'], 1), o.get('status')) for o in r['others']])

"""For an orbit file (env ORB) and a list of exposure names: find the chip that holds the predicted place in the viewer and run the
blind search there with the region 3 sigma + GROW (not smaller than MINRAD). Usage: ext_follow.py LO_HI_BY_BAND name [name ...]"""
import sys, os, re, json, numpy as np
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import ext_search as ES, fetch
RNG = {'g': (19.6, 22.0), 'r': (19.0, 21.5), 'i': (19.0, 21.3), 'z': (19.0, 21.3), 'Y': (18.8, 21.3)}
if __name__ == '__main__':
    x, t0, C = ES.load_orbit(); tag = os.environ.get('TAG', ''); grow = float(os.environ.get('GROW', 5)); minrad = float(os.environ.get('MINRAD', 10))
    for name in sys.argv[1:]:
        d, t = name.split('_')[1:3]; mjd = Time(f'20{d[:2]}-{d[2:4]}-{d[4:6]}T{t[:2]}:{t[2:4]}:{t[4:6]}', scale='utc').mjd + 45 / 86400
        pra, pde, dist, P, rate = ES.sky(mjd + 2400000.5, x, t0, C); w = np.sqrt(np.linalg.eigvalsh(P)); me = None
        for layer in ('ls-dr10', 'ls-dr11'):
            for cut in ({}, {'cut': ''}):
                try: txt = fetch.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{pra:.5f}', dec=f'{pde:.5f}', layer=layer, **cut), tries=2).text
                except Exception: continue
                rows = re.findall(r'/viewer/ccd/' + layer + r'/decam-(\d+)-(\w+)\.xhtml[^>]*>decam (\w+) [^<]*</a>,\s*([\d.]+) sec \(x,y ~ (\d+),(\d+)\).*?(c4d_\d{6}_\d{6})', txt, re.S)
                m = [r for r in rows if r[6] == name]
                if m: me = (m[0], layer); break
            if me: break
        print('==', name, 'pred %.5f %+.5f, 1-sigma %.1f x %.1f arcsec, rate %+.2f %+.2f arcsec/h;' % (pra, pde, w[1], w[0], *rate), 'chip:', me and (me[0][0], me[0][1], me[0][2], 'x,y', me[0][4], me[0][5], me[1]), flush=True)
        if not me: continue
        r = me[0]; lo, hi = RNG.get(r[2], (19.0, 21.5))
        try: res = ES.search(name, int(r[0]), me[1], lo, hi, [r[1]], grow=grow, minrad=minrad)
        except Exception as e: print('   search failed:', str(e)[:200]); continue
        json.dump(res, open(ES.OUT + f'search_{name}{tag}.json', 'w'), indent=1); c = res['chips'][0]
        print('   mid %s  region %.0f x %.0f arcsec, share on chip %.2f, S/N 20 at mag %.1f, sources in region %d' % (c['mid_utc'], *c['half_axes'], c['region_share_on_chip'], c['mag_at_sn20'], c['n_sources_in_region']))
        for s in res['bright_rejected']: print('   rejected: mag %.2f S/N %.0f size %.2f offset E %+.1f N %+.1f: %s' % (s['mag'], s['sn'], s['size_ratio'], *s['offset_EN'], s['why']))
        for s in res['candidates']: print('   CANDIDATE: mag %.2f S/N %.0f size %.2f  RA %.6f Dec %+.6f  offset E %+.2f N %+.2f  other nights %s' % (s['mag'], s['sn'], s['size_ratio'], s['ra'], s['dec'], *s['offset_EN'], [(f_['filter'], f_['date_obs'][:10], round(f_['forced_sn'], 1)) for f_ in s['other_nights']]), flush=True)

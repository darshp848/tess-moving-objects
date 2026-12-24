"""Reviewer: list the Legacy Surveys viewer exposures (layer, CCD, band, exposure time, file) at each measured place. One request at a time."""
import sys, json, re, time, requests
H = {'User-Agent': 'python-requests research-script'}
def get(u, **p):
    for k in range(4):
        try:
            r = requests.get(u, params=p, headers=H, timeout=120)
            if r.status_code == 200: return r
            e = r.status_code
        except Exception as x: e = repr(x)[:100]
        time.sleep(10 * (k + 1))
    raise RuntimeError('failed %s %s' % (u, e))
def lst(ra, de):
    o = {}
    for y in ('ls-dr11', 'ls-dr10'):
        try: s = get('https://www.legacysurvey.org/viewer/exposures/', ra='%.5f' % ra, dec='%.5f' % de, layer=y).text
        except Exception as e: print('  LIST FAILED', y, e); continue
        for c, b, ex, xy, f in re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml[^>]*>decam (\w+) [^<]*</a>,\s*([\d.]+) sec \(x,y ~ ([\d,\- ]+)\).*?(c4d_\d{6}_\d{6})' % y, s, flags=re.S):
            o.setdefault(f, dict(layer=y, ccd=c, band=b, exptime=float(ex), xy=xy))
    return o
if __name__ == '__main__':
    obs = json.load(open(sys.argv[1])); out = {}
    for o, L in obs.items():
        for t, ra, de, s, nm in L:
            E = lst(ra, de); out[o + ' ' + nm] = E; me = E.get(nm.split()[0])
            print(o, nm, 'n exposures', len(E), 'this one:', me, flush=True)
            if me:
                hms = nm.split()[0][-6:]; st = (int(hms[:2]) * 3600 + int(hms[2:4]) * 60 + int(hms[4:])) / 86400; mid = int(t) + st + me['exptime'] / 2 / 86400
                print('    name time + half exposure = %.6f ; file has %.6f ; difference %.1f s' % (mid, t, (t - mid) * 86400))
            json.dump(out, open(sys.argv[2], 'w'), indent=1)

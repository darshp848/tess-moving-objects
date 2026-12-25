"""For each accepted position: which images of the Legacy viewer cover the same sky place on other nights? usage: places.py OBJ -> /tmp/w/q/places_OBJ.json"""
import json, sys, re, requests, numpy as np, pred; from concurrent.futures import ThreadPoolExecutor; from astropy.time import Time
RX = re.compile(r'CCD (\S+) (\S+) (\d+) (\w+) , ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d{6}_\d{6}|k4m_\d{6}_\d{6}|ksb_\d{6}_\d{6}).*?MJD ([\d.]+)'); o = sys.argv[1]
def one(p):
    L = {}; msg = []
    for lay in ('ls-dr11', 'ls-dr10', 'ls-dr9'):
        try: r = requests.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra='%.5f' % p['ra_deg'], dec='%.5f' % p['dec_deg'], layer=lay), headers={'User-Agent': 'python-astro-client/1.0'}, timeout=60); t = re.sub(r'\s+', ' ', re.sub('<[^>]*>', ' ', r.text)); msg.append((lay, r.status_code, len(t)))
        except Exception as e: msg.append((lay, repr(e)[:50])); continue
        for g in RX.findall(t): L.setdefault((g[0], g[2], g[3]), dict(id=f'{g[0].lower()}-{g[2]}-{g[3]}', filt=g[1], exptime=float(g[4]), x=int(g[5]), y=int(g[6]), name=g[7], mjd=float(g[8]), lay=lay))
    return p['image'], dict(place=[p['ra_deg'], p['dec_deg']], mjd=Time(p['utc_mid'].rstrip('Z')).mjd, others=list(L.values()), msg=msg)
P = json.load(open(pred.R / 'positions.json'))[o]['positions']
with ThreadPoolExecutor(3) as ex: D = dict(ex.map(one, P))
json.dump(D, open(f'/tmp/w/q/places_{o}.json', 'w'), indent=0)
for k, d in D.items(): L = [q for q in d['others'] if abs(q['mjd'] - d['mjd']) > .6]; n = {int(q['mjd'] + .2) for q in L}; print(k, d['place'], len(L), 'images on', len(n), 'other nights', sorted({(q['filt'], round(q['exptime']), Time(q['mjd'], format='mjd').isot[:10]) for q in L})[:9], d['msg'] if not L else '')

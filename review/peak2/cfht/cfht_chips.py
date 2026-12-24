"""For each MegaPrime 'p' exposure of the list: read all extension headers from CADC (fhead), find the chip(s) whose
header WCS puts the predicted place on or near the chip (the header WCS is linear and can be off by many arcsec, so a
150 px margin is kept), and download those chips (cutout=[extension]). Public data, no login, at most 3 requests at once."""
import sys, os, json, time, requests, numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
D = '/home/user/work-r/peak2cfht/dl/'; UA = {'User-Agent': 'astro-research-client/1.0'}
B = 'https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/data/pub/CFHT/'
def get(url, tries=4, timeout=240):
    err = None
    for k in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            if r.status_code == 200: return r
            err = r.status_code
        except Exception as e: err = type(e).__name__
        time.sleep(5 * (k + 1))
    raise RuntimeError('CADC request failed: %s' % err)
def headers(obs):
    f = D + f'{obs}p.fhead'
    if not os.path.exists(f): open(f, 'wb').write(get(B + f'{obs}p.fits.fz?fhead=true').content)
    s = open(f, 'rb').read().decode('latin1'); out = []; i = 0
    # header units as text; split on the END card
    cards = [s[j:j + 80] for j in range(0, len(s) - 79, 80)] if '\n' not in s[:2000] else None
    if cards is None:
        lines = s.split('\n'); cur = []
        for l in lines:
            if l.strip() == 'END': out.append(fits.Header.fromstring('\n'.join(cur), sep='\n')); cur = []
            elif l.strip(): cur.append(l[:80])
        return out
    cur = []
    for c in cards:
        if c.strip() == 'END': out.append(fits.Header.fromstring(''.join(cur))); cur = []
        elif c.strip(): cur.append(c)
    return out
def one(p):
    H = headers(p['obs']); res = []
    for k, h in enumerate(H):
        if 'CRPIX1' not in h or 'CD1_1' not in h: continue
        x, y = map(float, WCS(h).all_world2pix(p['ra'], p['dec'], 0)); nx, ny = 2112, 4644
        if -150 < x - 32 < 2048 + 150 and -150 < y < 4612 + 150:
            res.append(dict(ext=k, extname=h.get('EXTNAME'), x=x, y=y, inside=bool(32 + 20 < x < 2080 - 20 and 20 < y < 4612 - 20)))
    for r in res:
        f = D + f"{p['obs']}p_{r['ext']}.fits.fz"
        if not os.path.exists(f):
            b = get(B + f"{p['obs']}p.fits.fz?cutout=%5B{r['ext']}%5D").content; open(f + '.part', 'wb').write(b); os.rename(f + '.part', f)
        r['file'] = f
    return dict(obs=p['obs'], band=p['band'], mjd_start_caom=p['mjd_start'], chips=res)
if __name__ == '__main__':
    P = json.load(open(HERE + 'predictions.json'))['predictions']; P = [p for p in P if p['mjd_start'] < 56000]
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, P))
    for r in R: print(r['obs'], r['band'], '%.4f' % r['mjd_start_caom'], [(c['ext'], c['extname'], round(c['x']), round(c['y']), c['inside']) for c in r['chips']], flush=True)
    json.dump(R, open('/home/user/work-r/peak2cfht/out/chips.json', 'w'), indent=1)

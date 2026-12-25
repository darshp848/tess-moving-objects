"""Raw DECam chips from the NOIRLab Data Lab cutout service. layout: header of each extension of one exposure (first 100 kB only) -> S/q/declayout.json"""
import os, sys, json, requests, numpy as np, warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor; from astropy.io import fits; from astropy.wcs import WCS
S = os.environ['S']; U = 'https://datalab.noirlab.edu/svc/cutout'; H = {'User-Agent': 'python-astro-client/1.0'}
def head(ref, e, ra, de):
    for k in range(3):
        try:
            with requests.get(U, params=dict(col='', siaRef=ref + '.fits.fz', extn=e, POS=f'{ra:.6f},{de:.6f}', SIZE='0.03,0.03'), headers=H, timeout=40, stream=True) as r:
                if r.status_code != 200: return None
                b = b''
                for c in r.iter_content(28800):
                    b += c
                    if len(b) >= 86400: break
            hs = []; i = 0
            while i < len(b) - 2880 and len(hs) < 2:
                j = i
                while j < len(b) and not any(b[k:k + 80].startswith(b'END' + b' ' * 10) for k in range(j, min(j + 2880, len(b)), 80)): j += 2880
                h = fits.Header.fromstring(b[i:j + 2880].decode('latin1')); hs.append(h); i = j + 2880
                if h.get('NAXIS', 0) == 2: break
            m = hs[0].copy(); [m.set(k, v) for k, v in hs[-1].items() if k and k not in ('COMMENT', 'HISTORY')] if len(hs) > 1 else None; return m
        except Exception as x: err = x
    return None
def get(ref, e, ra, de):
    f = f'{S}/dlab/{ref}_{e}.fits'
    if not os.path.exists(f):
        r = requests.get(U, params=dict(col='', siaRef=ref + '.fits.fz', extn=e, POS=f'{ra:.6f},{de:.6f}', SIZE='0.03,0.03'), headers=H, timeout=100); r.raise_for_status(); open(f + '.p', 'wb').write(r.content); os.replace(f + '.p', f)
    return f
if __name__ == '__main__':
    ref, ra, de = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    with ThreadPoolExecutor(4) as p: R = list(p.map(lambda e: (e, head(ref, e, ra, de)), range(1, 63)))
    out = {}
    for e, h in R:
        if h is None: print(e, 'none'); continue
        x, y = map(float, WCS(h).all_world2pix(ra, de, 0, quiet=True)); out[e] = dict(name=h.get('EXTNAME'), num=h.get('CCDNUM'), hdr={k: h.get(k) for k in ('CRVAL1', 'CRVAL2', 'CRPIX1', 'CRPIX2', 'CD1_1', 'CD1_2', 'CD2_1', 'CD2_2', 'NAXIS1', 'NAXIS2', 'TELRA', 'TELDEC', 'DATE-OBS', 'EXPTIME', 'FILTER', 'OBJECT')}, x=x, y=y)
    json.dump(out, open(S + '/q/declayout.json', 'w'), indent=0); k = [e for e in out if -50 < out[e]['x'] < 2210 and -50 < out[e]['y'] < 4210]; print(len(out), [(e, out[e]['name'], round(out[e]['x']), round(out[e]['y'])) for e in k]); print(out[min(out)])
def chip(ref, ra, de, pad=0):
    """Extension that holds the place, from the pointing of one header and the layout table. -> [(ext, name, x, y)], header"""
    L = json.load(open(S + '/q/declayout.json')); h = head(ref, 1, ra, de)
    if h is None: return None, None
    out = []
    for e, l in L.items():
        w = WCS(naxis=2); w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; w.wcs.crval = [h['CRVAL1'], h['CRVAL2']]; q = l['hdr']; w.wcs.crpix = [q['CRPIX1'], q['CRPIX2']]; w.wcs.cd = [[q['CD1_1'], q['CD1_2']], [q['CD2_1'], q['CD2_2']]]; x, y = map(float, w.all_world2pix(ra, de, 0))
        if -pad < x < 2160 + pad and -pad < y < 4146 + pad: out.append((int(e), l['name'], round(x), round(y)))
    return out, h

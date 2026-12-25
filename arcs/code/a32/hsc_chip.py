"""Which HSC CCD holds A5: public FITS headers shown by SMOKA (no pixels). The CCD layout is read once from the 112 headers of exposure HSCE00202256."""
import re, html, json, os, sys, time, urllib.request, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import pred; from astropy.wcs import WCS; from astropy.io import fits; from astropy.time import Time
D = '/tmp/w/a32/hdr/'; os.makedirs(D, exist_ok=True)
def head(fr, date):
    f = D+fr+'.json'
    if os.path.exists(f): return json.load(open(f))
    for k in range(4):
        try: t = urllib.request.urlopen(urllib.request.Request(f'https://smoka.nao.ac.jp/info.jsp?frameid={fr}&date_obs={date}&i=0', headers={'User-Agent': 'python-client'}), timeout=60).read().decode('utf8', 'replace'); break
        except Exception as e: t = ''; time.sleep(5*2**k)
    h = {}
    for l in html.unescape(re.sub(r'<[^>]*>', '', t)).splitlines():
        m = re.match(r'([A-Z0-9_-]{1,8}) *= *(\'[^\']*\'|[-+.\dEe]+|T|F) *(/|$)', l)
        if m: v = m[2]; h[m[1]] = v.strip("' ") if v[0] == "'" else v if v in 'TF' else float(v)
    if h: json.dump(h, open(f, 'w'))
    time.sleep(.5); return h
def wcs(h, crpix=None):
    q = fits.Header(); [q.set(k, h[k]) for k in ('CRVAL1', 'CRVAL2', 'CD1_1', 'CD1_2', 'CD2_1', 'CD2_2')]; q['CTYPE1'], q['CTYPE2'] = 'RA---TAN', 'DEC--TAN'; q['CRPIX1'], q['CRPIX2'] = crpix or (h['CRPIX1'], h['CRPIX2']); return WCS(q)
fid = lambda base, i: 'HSCA%08d' % (int(base)*100+i)
if __name__ == '__main__':
    import glob
    lay = {}                                    # layout from the 61 frames whose header SMOKA shows (suffix 00-48, 100-111); the rest from the half-turn symmetry of the camera
    for f in glob.glob(D+'HSCA2022*.json'):
        h = json.load(open(f)); i = int(f[-7:-5])+(100 if 'HSCA202257' in f else 0)
        if 'CRPIX1' in h: lay[i] = (h['CRPIX1'], h['CRPIX2'], int(h['DET-ID']))
    cen = {i: (1072.5-l[0], 2121-l[1]) for i, l in lay.items() if l[2] < 104}; print('layout', len(cen)); sym = {}
    for i, c in cen.items():
        if min(np.hypot(c[0]+q[0], c[1]+q[1]) for q in cen.values()) > 900: sym[-1-i] = (1072.5+c[0], 2121+c[1], -1)
    print('by symmetry', len(sym), flush=True); lay = {**{i: lay[i] for i in cen}, **sym}; s, f = pred.fit('A5'); out = []
    for q in sorted([q for q in json.load(open('/tmp/w/a32/smoka/A5/smoka.json')) if q[6] == 'HSC' and q[0] < .9 and float(q[4]) > 20], key=lambda q: q[2]):
        b = q[1][4:10]; h = head(fid(b, 20), q[2]); mid = Time((h['MJD-STR']+h['MJD-END'])/2, format='mjd').isot; ra, de, C = pred.at(s, f, [mid], ['T14']); best = []
        for i, l in lay.items(): x, y = wcs(h, (l[0], l[1])).all_world2pix(ra[0], de[0], 0); best.append((min(x, 2143-x, y, 4240-y), i, float(x), float(y)))
        ed, i, x, y = max(best); e = np.sqrt(np.linalg.eigvalsh(C[0]))
        r = dict(exposure='HSCE%08d' % int(b), frame=fid(b, i) if i >= 0 else 'not named: header not shown', ccd=lay[i][2], mid=mid, exptime=h['EXPTIME'], filter=h.get('FILTER01'), object=h.get('OBJECT'), prop=h.get('PROP-ID'), airmass=h.get('AIRMASS'), inst_pa=h.get('INST-PA'), seeing=h.get('SEEING'), ra=float(ra[0]), dec=float(de[0]), err=[float(e[1]), float(e[0])], xy=[round(x), round(y)], edge_px=round(float(ed)), sep=q[0], on_chip=bool(ed > 0)); out.append(r); print(r, flush=True)
    json.dump(out, open('/tmp/w/a32/hsc_chip.json', 'w'), indent=1)

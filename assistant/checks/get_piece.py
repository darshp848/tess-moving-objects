"""Fetch one chip (extension 17, with the main header) of the public DECam image c4d_250601_032153 from NOIRLab's archive.
The owner approved this one download. Stops above 25 MB. Prints header facts only: no pixel value is shown or measured."""
import hashlib, os, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8'); S = r'.'
d = S + r'\piece2025'; os.makedirs(d, exist_ok=True); out = d + r'\c4d_250601_032153_ooi_r_v1_ext17.fits.fz'; CAP = 25_000_000
if not os.path.exists(out):
    r = urllib.request.urlopen(urllib.request.Request('https://astroarchive.noirlab.edu/api/retrieve/282ac50301481abd7ead3027fc88bb61/?hdus=0,17', headers={'User-Agent': 'python-urllib'}), timeout=50)
    print('status', r.status, r.headers.get('Content-Type'), 'length', r.headers.get('Content-Length')); n = 0
    with open(out + '.part', 'wb') as f:
        while b := r.read(1 << 18):
            n += len(b); f.write(b)
            if n > CAP: break
    if n > CAP: os.remove(out + '.part'); sys.exit(f'stopped: more than {CAP / 1e6:.0f} MB, partial file removed')
    os.replace(out + '.part', out)
B = open(out, 'rb').read(); print(len(B), 'bytes; sha256', hashlib.sha256(B).hexdigest()); p = 0; k = 0
while p < len(B) and B[p:p + 8] in (b'SIMPLE  ', b'XTENSION') and k < 5:
    H = {}; q = p
    while True:
        c = B[q:q + 80].decode('ascii', 'replace'); q += 80; key = c[:8].strip()
        if key == 'END' or q > len(B): break
        if c[8] == '=': H.setdefault(key, c[10:].split(' /')[0].strip().strip("'").strip())
    q = p + -(-(q - p) // 2880) * 2880; g = lambda x: int(H.get(x, 0)); size = 0
    if g('NAXIS'): size = abs(g('BITPIX')) // 8 * g('NAXIS1') * (g('NAXIS2') if g('NAXIS') > 1 else 1) + g('PCOUNT')
    print('part', k, {x: H[x] for x in ('EXTNAME', 'CCDNUM', 'DATE-OBS', 'EXPTIME', 'EXPNUM', 'FILTER', 'PROPID', 'OBJECT', 'ZNAXIS1', 'ZNAXIS2', 'CRVAL1', 'CRVAL2', 'CRPIX1', 'CRPIX2', 'CENRA1', 'CENDEC1', 'CTYPE1', 'MAGZERO', 'FWHM') if x in H}); p = q + -(-size // 2880) * 2880; k += 1
print('read to byte', p, 'of', len(B))

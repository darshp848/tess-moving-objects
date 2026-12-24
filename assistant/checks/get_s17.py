"""Fetch single chips (with the main header) of public DECam images for the Sector 17 object. Extension = archive hdu_idx + 1.
At most 15 MB each. Prints header facts and how far the predicted place is from the chip edge; no pixel value is shown or measured."""
import hashlib, json, math, os, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); D = 'piece_s17'; os.makedirs(D, exist_ok=True); CAP = 15_000_000
W = [('c4d_231025_031208_ooi_i_v1', '07a7157ae3bd86af99b245557fb61935', 2, 26.0929, 17.8427), ('c4d_240908_081941_ooi_i_v1', 'a9b25e11038ca0aa440b568f6bf219d9', 6, 30.5263, 17.5114),
     ('c4d_241109_023556_ooi_i_v1', 'fd56b0b64acc967f13b554cd63dc2bec', 51, 28.7977, 16.6079)]
def header(B, p):
    H = {}; q = p
    while q < len(B):
        c = B[q:q + 80].decode('ascii', 'replace'); q += 80; k = c[:8].strip()
        if k == 'END': break
        if c[8] == '=': H.setdefault(k, c[10:].split(' /')[0].strip().strip("'").strip())
    g = lambda x: int(H.get(x, 0)); q = p + -(-(q - p) // 2880) * 2880; size = abs(g('BITPIX')) // 8 * g('NAXIS1') * (g('NAXIS2') if g('NAXIS') > 1 else 1) + g('PCOUNT') if g('NAXIS') else 0
    return H, q + -(-size // 2880) * 2880
rec = []; pick = [int(a) for a in sys.argv[1:]] or range(len(W))          # numbers of the images to do; none = all
for n, md, ext, ra, de in [W[i] for i in pick]:
    out = f'{D}/{n}_ext{ext}.fits.fz'
    if not os.path.exists(out):
        r = urllib.request.urlopen(urllib.request.Request(f'https://astroarchive.noirlab.edu/api/retrieve/{md}/?hdus=0,{ext}', headers={'User-Agent': 'python-urllib'}), timeout=60); k = 0
        with open(out + '.part', 'wb') as f:
            while b := r.read(1 << 18):
                k += len(b); f.write(b)
                if k > CAP: break
        if k > CAP: os.remove(out + '.part'); print(n, 'stopped: too large'); continue
        os.replace(out + '.part', out)
    B = open(out, 'rb').read(); H0, p = header(B, 0); H, e = header(B, p); a, b = float(H['CENRA1']), float(H['CENDEC1'])
    dx = 0.1492 - abs((ra - a) * math.cos(math.radians(de))); dy = 0.0746 - abs(de - b)
    x = {'file': os.path.basename(out), 'bytes': len(B), 'sha256': hashlib.sha256(B).hexdigest(), 'chip': H.get('EXTNAME'), 'ccdnum': H.get('CCDNUM'), 'dateobs': H0.get('DATE-OBS'), 'exptime': H0.get('EXPTIME'), 'expnum': H0.get('EXPNUM'), 'filter': H0.get('FILTER'),
         'proposal': H0.get('PROPID'), 'magzero': H0.get('MAGZERO') or H.get('MAGZERO'), 'fwhm_px': H.get('FWHM'), 'chip_centre': [a, b], 'place_to_edge_arcsec': [round(dx * 3600), round(dy * 3600)], 'complete': e == len(B)}
    rec.append(x); print(json.dumps(x))
if len(rec) == len(W): json.dump(rec, open(D + '/facts.json', 'w'), indent=1); print('all three: facts.json written')

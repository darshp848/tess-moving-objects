"""Step 2: position, magnitude, static check, known asteroids for each night with S/N >= 5. Writes scratch nights.json."""
import sys, os, io, json, math, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import night, static, meas, hunt, ls1
from astropy.time import Time; from astropy.io import fits
P = night.meas and '/tmp/claude-0/s/710951617327/scratchpad/p3/'; MAG = night.MAG
def coadd(ra, de, mag):
    """Flux in the Legacy DR10 coadd at the place (highest within 1") as a fraction of the object's flux, per filter."""
    out = {}
    for b in mag:
        try:
            r = ls1.get('https://www.legacysurvey.org/viewer/fits-cutout', dict(ra=ra, dec=de, layer='ls-dr10', pixscale=.262, size=180, bands=b)); h = fits.open(io.BytesIO(r.content))[0]; a = np.squeeze(h.data).astype(float)
            if not np.any(a): out[b] = 'no image'; continue
            sg = 1.3 / .262 / 2.355; f = night.gaussian_filter(a - np.median(a), sg) * 4 * math.pi * sg ** 2; n = 90; yy, xx = np.mgrid[:180, :180]; k = np.hypot(xx - 89.5, yy - 89.5) * .262 < 1.; s = 1.4826 * np.median(abs(f - np.median(f))); F = 10 ** (.4 * (22.5 - mag[b])); out[b] = dict(frac=round(float(f[k].max() / F), 3), sigma=round(float(s / F), 3), sn=round(float(f[k].max() / s), 1))
        except Exception as e: out[b] = repr(e)[:80]
    return out
def sbid(ra, de, jd, site):
    """JPL small-body identification within 60"; returns names, separations, V."""
    c = math.cos(math.radians(de)); f = lambda x: f'{int(x):02d}-{int(x * 60 % 60):02d}-{x * 3600 % 60:05.2f}'; h = 60 / 3600
    r = ls1.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', {'mpc-code': site, 'obs-time': Time(jd, format='jd').strftime('%Y-%m-%d_%H:%M:%S'), 'mag-required': 'false', 'two-pass': 'true', 'suppress-first-pass': 'true', 'fov-ra-center': f(ra / 15), 'fov-dec-center': f(de), 'fov-ra-hwidth': round(h / c, 5), 'fov-dec-hwidth': round(h, 5), 'req-elem': 'false'}, tries=2, timeout=500).json(); return dict(n=r.get('n_second_pass', r.get('n_first_pass')), fields=r.get('fields_second'), rows=r.get('data_second_pass', [])[:8], note=r.get('message') or r.get('error'))
if __name__ == '__main__':
    R = json.load(open(P + 'r_ps1.json')); out = []
    for o in R:
        if o.get('sn', 0) < 5: continue
        st, _ = pickle.load(open(P + 'st_ps1_%s.pkl' % o['night'][:10], 'rb')); C = night.place(o['jd_mid'], 'F51'); ra, de = night.tan(C[0], C[1], o['dE'], o['dN']); ra, de = float(ra), float(de); i = int(round(o['dE'] / st['g'])) + st['n']; j = int(round(o['dN'] / st['g'])) + st['n']; mg = {}
        for f in 'griz':
            q = [p for p in st['per'] if ('.wrp.%s.' % f) in p['name'] and p['w'] > 0]
            if q: a = sum(p['num'][j, i] for p in q); b = sum(p['den'][j, i] for p in q); A = a / b; e = o['noise_scale'] / math.sqrt(b); mg[f] = [round(float(MAG[f] + C[3] - 2.5 * math.log10(max(A, .01))), 2), round(float(1.0857 * e / max(A, .01)), 2), round(float(A / e), 1)]
        m = {f: v[0] for f, v in mg.items() if v[2] > 2}; col = dict(g=.9, r=0, i=-.45, z=-.85); r0 = np.average([v[0] - col[f] for f, v in mg.items()], weights=[1 / v[1] ** 2 for v in mg.values()]); mm = {f: float(r0 + col[f]) for f in 'griz'}; o['ra'], o['dec'] = ra, de; o['mag'] = mg
        o['static'] = static.check(ra, de, o['jd_mid'], mm); o['coadd'] = coadd(ra, de, mm)
        k = [x for x in o['static'] if x.get('expected', 0) >= 5]; print(o['night'], round(ra, 6), round(de, 6), mg, 'inj', np.round(o['inj'], 3).tolist(), 'deep other-night images', len(k), 'nights', len({x['image'][5:11] for x in k}), 'highest S/N', max([x['sn'] for x in k], default=None), 'coadd', o['coadd'], flush=True); out.append(o); json.dump(out, open(P + 'nights.json', 'w'), default=float)

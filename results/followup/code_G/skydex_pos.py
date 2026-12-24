"""Session G: is any reported position in a SkyDex clone (ADES .psv files, and CSV tables with time + ra + dec columns) on the path of our orbit?
skydex_pos.py CLONE FIT.json [FIT2.json ...] : for every position with a time between 2010 and 2027, distance to each orbit's place at that time (Earth's centre).
Prints positions within 120 arcsec, and counts what was read. Files are read as data only."""
import sys, os, csv, json, re, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../code_F')); import nb
from astropy.time import Time
csv.field_size_limit(10**8); root = sys.argv[1]; T, RA, DE, SRC = [], [], [], []
def tparse(s):
    s = s.strip()
    try:
        if re.match(r'^\d{4}-\d\d-\d\dT', s): return Time(s.rstrip('Z'), format='isot', scale='utc').mjd
        v = float(s)
        if 2455000 < v < 2462000: return v - 2400000.5
        if 55000 < v < 62000: return v
    except Exception: pass
    return None
nf = 0
for d, _, fs in os.walk(root):
    if '.git' in d: continue
    for f in fs:
        p = os.path.join(d, f); lf = f.lower()
        if not lf.endswith(('.psv', '.csv')) or os.path.getsize(p) > 3e7: continue
        try:
            with open(p, encoding='utf8', errors='replace', newline='') as h:
                L = [l for l in h if not l.startswith(('#', '!'))]
            if not L: continue
            sep = '|' if lf.endswith('.psv') else ','; hd = [c.strip().lower() for c in L[0].split(sep)]
            tc = next((i for i, c in enumerate(hd) if c in ('obstime', 'obs_time', 'mjd', 'jd', 'mjd_utc', 'time', 'date_obs', 'epoch_mjd', 'mjd_mid', 'jd_utc', 'obs_mjd', 'mjd_mid_utc')), None); rc = next((i for i, c in enumerate(hd) if c in ('ra', 'ra_deg', 'radeg', 'ra_j2000')), None); dc = next((i for i, c in enumerate(hd) if c in ('dec', 'dec_deg', 'decdeg', 'dec_j2000')), None)
            if None in (tc, rc, dc): continue
            nf += 1
            for l in L[1:]:
                c = l.split(sep)
                try: t = tparse(c[tc]); a = float(c[rc]); b = float(c[dc])
                except (ValueError, IndexError): continue
                if t is None or not 55000 < t < 61500 or not (0 <= a <= 360 and -90 <= b <= 90): continue
                T.append(t); RA.append(a); DE.append(b); SRC.append(os.path.relpath(p, root))
        except Exception: pass
T, RA, DE = map(np.array, (T, RA, DE)); print('files with positions: %d, positions: %d' % (nf, len(T)))
for fj in sys.argv[2:]:
    F = json.load(open(fj)); y = np.array(F['state']); ep = F['epoch_mjd_tdb']; g = np.linspace(55000, 61500, 6501); f = nb.integrate(y[:3], y[3:], ep, g, rtol=1e-10); a, d, _ = nb.observe(f, g, nb.earth(g)); a = np.unwrap(np.radians(a)); ai = np.degrees(np.interp(T, g, a)) % 360; di = np.interp(T, g, d)
    s = np.hypot(((RA - ai + 180) % 360 - 180) * np.cos(np.radians(DE)), DE - di) * 3600; k = np.argsort(s); print(fj, ': nearest positions (arcsec; daily interpolation, good to a few arcsec):')
    for j in k[:6]: print('   %.0f"  MJD %.3f RA %.5f Dec %.5f  %s' % (s[j], T[j], RA[j], DE[j], SRC[j][:100]))
    print('   within 120": %d, within 0.5 deg: %d' % ((s < 120).sum(), (s < 1800).sum()))

"""Known-object checks for one orbit. Use: known.py <name> <state.json> <kdir> <gct.tgz> <skydex> <test: itf|mpcorb|lists|jpl|all>
state.json: {"state":[6, barycentric ICRF, au and au/day], "epoch": JD TDB, "times":[MJD UTC of the reported positions]}.
Every check also gets a control: planted lines, or a real object that must come back."""
import sys, json, gzip, os, re, time, tarfile, urllib.request, urllib.parse, numpy as np
sys.path.insert(0, os.environ.get('ORB', '.')); import orb
name, sf, KD, GCT, SKY, what = sys.argv[1:7]; J = json.load(open(sf)); X = np.array(J['state']); EP = J['epoch']; MU = orb.GMS
G = np.arange(2451544.5, 2461500.5, 2.0); T = orb.Traj(X, EP, G[0] - 60, G[-1] + 60); RA, DE, DI = [q[:, 0] for q in T.sky(G, orb.earth(G).T)]
U = np.c_[np.cos(np.radians(DE)) * np.cos(np.radians(RA)), np.cos(np.radians(DE)) * np.sin(np.radians(RA)), np.sin(np.radians(DE))]
from scipy.interpolate import CubicSpline
CU = CubicSpline(G, U)
def unit(ra, de): ra, de = np.radians(ra), np.radians(de); return np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], -1)
def sep(jd, ra, de): return np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(CU(jd) - unit(ra, de), axis=-1) / 2, 0, 1))) * 3600
def rd(u): return np.degrees(np.arctan2(u[..., 1], u[..., 0])) % 360, np.degrees(np.arcsin(u[..., 2] / np.linalg.norm(u, axis=-1)))
def jdymd(y, m, d): a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3; return np.floor(d) + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045.5 + d % 1
def itf():
    """all lines of the isolated tracklet file; geocentric path, so the observer's parallax adds up to 0.4 arcsec (at 20 au)"""
    t0 = time.time(); fake = []
    for jd in (2454800.3, 2458512.6, 2459900.7):
        ra, de = rd(CU(jd)); y, m, d = [(2008, 11, 29.8), (2019, 1, 29.1), (2022, 11, 17.2)][len(fake)]; h = ra / 15; s = abs(de); fake.append('     PLANT0%d  C%04d %02d %08.5f %02d %02d %06.3f%s%02d %02d %05.2f         21.9 r      W84' % (len(fake) + 1, y, m, d, int(h), int(h * 60 % 60), h * 3600 % 60, '-' if de < 0 else '+', int(s), int(s * 60 % 60), s * 3600 % 60))
    b = gzip.open(KD + '/itf.txt.gz').read().decode('latin1').split('\n'); n = len(b); b = b + fake; hits = []; used = 0; bad = 0
    for i in range(0, len(b), 500000):
        L = [l for l in b[i:i + 500000] if len(l) > 55]; A = np.array([l[15:56].ljust(41) for l in L], 'U41')
        ch = A.view('U1').reshape(len(A), 41); f = lambda a, z: np.char.strip(np.ascontiguousarray(ch[:, a:z]).view('U%d' % (z - a))[:, 0])
        def num(a):
            try: return a.astype(float)
            except ValueError:
                o = np.full(len(a), np.nan)
                for k, x in enumerate(a):
                    try: o[k] = float(x)
                    except ValueError: pass
                return o
        y, m, d, h, mi, s, dd, dm, ds = [num(f(*q)) for q in ((0, 4), (5, 7), (8, 17), (17, 19), (20, 22), (23, 29), (30, 32), (33, 35), (36, 41))]; sg = np.where(ch[:, 29] == '-', -1, 1)
        ds = np.where(np.isfinite(ds), ds, 0); s = np.where(np.isfinite(s), s, 0); ok = np.isfinite(y + m + d + h + mi + dd + dm) & (y >= 2000) & (y < 2027); bad += (~ok).sum(); I = np.flatnonzero(ok); used += len(I)
        jd = jdymd(y[I], m[I], d[I]); ra = (h[I] + mi[I] / 60 + s[I] / 3600) * 15; de = sg[I] * (dd[I] + dm[I] / 60 + ds[I] / 3600); r = sep(jd, ra, de)
        for k in np.flatnonzero(r < 1800): hits.append((float(r[k]), float(jd[k]), float(ra[k]), float(de[k]), L[I[k]].rstrip()))
    hits.sort(); out = dict(lines=n, tested=used, unreadable_or_before_2000=int(bad), planted=[round(q[0], 1) for q in hits if 'PLANT' in q[4]]); hits = [q for q in hits if 'PLANT' not in q[4]]
    tr = {}
    for q in hits: tr.setdefault((q[4][5:12].strip(), int(q[1])), []).append(q)
    O = []
    for (k, _), v in tr.items():
        v.sort(key=lambda q: q[1]); d = dict(trk=k, sep=round(min(q[0] for q in v), 1), date=v[0][4][15:32].strip(), stn=v[0][4][77:80], n=len(v))
        if len(v) > 1 and v[-1][1] > v[0][1] + .002:
            dt = (v[-1][1] - v[0][1]) * 24; c = np.cos(np.radians(v[0][3])); d['rate'] = [round((v[-1][2] - v[0][2]) * c * 3600 / dt, 1), round((v[-1][3] - v[0][3]) * 3600 / dt, 1)]; a0, d0 = rd(CU(v[0][1])); a1, d1 = rd(CU(v[-1][1])); d['orbit_rate'] = [round(float((a1 - a0) * c * 3600 / dt), 1), round(float((d1 - d0) * 3600 / dt), 1)]
        O.append(d)
    O.sort(key=lambda d: d['sep']); out.update(within_30=sum(d['sep'] < 30 for d in O), within_300=sum(d['sep'] < 300 for d in O), nearest=O[:12]); return out
def kep(a, e, inc, Om, w, M0, ep, jd):
    M = M0 + np.sqrt(MU / a**3) * (jd - ep); M = (M + np.pi) % (2 * np.pi) - np.pi; E = M + .85 * e * np.sign(M)
    for _ in range(5): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    if np.ndim(E):
        w_ = np.flatnonzero(abs(E - e * np.sin(E) - M) > 1e-10)
        for _ in range(40): E[w_] -= np.clip((E[w_] - e[w_] * np.sin(E[w_]) - M[w_]) / (1 - e[w_] * np.cos(E[w_])), -1, 1)
    x = a * (np.cos(E) - e); y = a * np.sqrt(np.maximum(1 - e * e, 0)) * np.sin(E); cO, sO, ci, si, cw, sw = np.cos(Om), np.sin(Om), np.cos(inc), np.sin(inc), np.cos(w), np.sin(w)
    X_ = (cO * cw - sO * sw * ci) * x + (-cO * sw - sO * cw * ci) * y; Y = (sO * cw + cO * sw * ci) * x + (-sO * sw + cO * cw * ci) * y; Z = sw * si * x + cw * si * y; c, s = np.cos(orb.OBL), np.sin(orb.OBL); return np.stack([X_, c * Y - s * Z, s * Y + c * Z], -1)
def orbits():
    if os.path.exists(KD + '/orb.npz'): z = np.load(KD + '/orb.npz'); return z['P'], z['N']
    P = []; N = []
    for fn in ('MPCORB.DAT.gz', 'DAILY.DAT'):
        t = (gzip.open(KD + '/' + fn) if fn.endswith('gz') else open(KD + '/' + fn, 'rb')).read().decode('latin1'); t = t[t.find('-----') if '-----' in t else 0:]
        for l in t.split('\n'):
            if len(l) < 104: continue
            try: q = [float(l[a:b]) for a, b in ((92, 103), (70, 79), (59, 68), (48, 57), (37, 46), (26, 35))]
            except ValueError: continue
            e = l[20:25]; v = lambda c: int(c) if c.isdigit() else ord(c) - 55
            try: ep = jdymd(100 * v(e[0]) + int(e[1:3]), v(e[3]), float(v(e[4])))
            except Exception: continue
            P.append(q + [ep]); N.append((l[:7].strip(), l[166:194].strip(), l[8:13].strip(), l[123:136].strip(), l[194:202].strip()))
    P = np.array(P); N = np.array(N, 'U28'); np.savez(KD + '/orb.npz', P=P, N=N); return P, N
def mpcorb():
    P, N = orbits()
    a, e = P[:, 0], P[:, 1]; an = np.radians(P[:, 2:6]); out = dict(orbits=len(P), dates={}); day = {}
    for m in J['times']: day.setdefault(int(m), m)
    from astropy.time import Time
    for k, m in sorted(day.items()):
        jd = m + 2400000.5 + 69.2 / 86400; ob = orb.earth(jd); sun = orb.body(10, jd); V = kep(a, e, *an.T, P[:, 6], jd - .1) + sun - ob; r = np.linalg.norm(V, axis=1); u = V / r[:, None]; s = np.degrees(np.linalg.norm(u - CU(jd), axis=1)); D = float(np.interp(jd, G, DI))
        far = np.flatnonzero((a > 5.5) & (s < 40)); far = far[np.argsort(s[far])][:4]; near = np.flatnonzero(s < 0.05); near = near[np.argsort(s[near])][:4]; f = lambda i: dict(name=N[i][1] or N[i][0], H=N[i][2], arc=N[i][3], a=round(a[i], 1), sep_deg=round(float(s[i]), 3), delta=round(float(r[i]), 1))
        out['dates'][Time(m, format='mjd').iso[:10]] = dict(ours_delta=round(D, 2), nearest_distant=[f(i) for i in far], any_within_0p05deg=[f(i) for i in near])
    el = orb.elements(X, EP); an_ = [np.radians(el[k]) for k in ('i', 'node', 'peri')]; h = lambda i, O: np.stack([np.sin(i) * np.sin(O), -np.sin(i) * np.cos(O), np.cos(i)], -1); ang = np.degrees(np.arccos(np.clip(h(an[:, 0], an[:, 1]) @ h(an_[0], an_[1]), -1, 1)))
    al = np.flatnonzero((ang < 8) & (a > 5.5) & (abs(a * (1 - e) - el['q']) < 0.25 * el['q'])); al = al[np.argsort(ang[al])][:12]; out['like_plane_and_q'] = [dict(name=N[i][1] or N[i][0], plane_angle=round(float(ang[i]), 2), a=round(a[i], 1), e=round(e[i], 3), q=round(a[i] * (1 - e[i]), 1), peri=round(P[i, 4], 1), our_peri=round(el['peri'], 1)) for i in al]
    # control: (2060) Chiron must be found at its Horizons place
    i = next(k for k, n in enumerate(N) if n[0] in ('02060',)); from orbtest import hz
    m = J['times'][0]; q = hz('2060;', [m], '500')[0]; jd = m + 2400000.5 + 69.2 / 86400; V = kep(a[i], e[i], *an[i], P[i, 6], jd - 0.1) + orb.body(10, jd) - orb.earth(jd); rr, dd = rd(V); out['control_chiron_off_arcsec'] = round(float(np.hypot((rr - float(q[3])) * np.cos(np.radians(dd)), dd - float(q[4])) * 3600), 1); return out
def lists():
    P = []; src = {}
    from datetime import datetime
    def jds(s):
        s = s.strip().rstrip('Z').replace(' ', 'T')
        try: return datetime.fromisoformat(s).toordinal() + 1721424.5 + (lambda q: (q.hour + q.minute / 60 + q.second / 3600) / 24)(datetime.fromisoformat(s))
        except ValueError: return None
    def table(t, delim, tag):
        h = None; k = 0
        for l in t.split('\n'):
            v = [x.strip().strip('"') for x in l.split(delim)]; lo = [x.lower() for x in v]
            ti = next((i for i, x in enumerate(lo) if x in ('obstime', 'utc', 'utc_mid', 'time_utc', 'date_utc', 'obs_time', 'mjd', 'mjd_utc', 'mjd_mid', 'jd', 'jd_utc', 'mjd_mid_utc', 'epoch_utc', 'mid_utc')), None); ri = next((i for i, x in enumerate(lo) if x in ('ra', 'ra_deg', 'radeg', 'ra_obs', 'ra_j2000')), None); di = next((i for i, x in enumerate(lo) if x in ('dec', 'dec_deg', 'decdeg', 'dec_obs', 'dec_j2000', 'de')), None)
            if None not in (ti, ri, di): h = (ti, ri, di, lo[ti]); continue
            if h is None or len(v) <= max(h[:3]): continue
            try: ra, de = float(v[h[1]]), float(v[h[2]])
            except ValueError: continue
            x = v[h[0]]
            try: q = float(x); jd = q + 2400000.5 if q < 1e5 else q
            except ValueError: jd = jds(x)
            if jd and G[1] < jd < G[-2] and 0 <= ra < 360.01 and abs(de) <= 90: P.append((jd, ra, de)); N.append(tag + ' ' + ' '.join(v)[:70]); k += 1
        src[tag.split('/')[0]] = src.get(tag.split('/')[0], 0) + k
    N = []; z = tarfile.open(GCT); nf = 0; bad = []
    for m in z.getmembers():
        if m.isfile() and re.search(r'\.(psv|csv|txt)$', m.name): nf += 1; table(z.extractfile(m).read().decode('utf-8', 'replace'), '|' if m.name.endswith('psv') else ',', 'OrbitSift/' + m.name)
    out = dict(orbitsift_files=nf); nf = 0; names = json.load(open(sf)).get('images', []); hitn = []
    for r, _, fs in os.walk(SKY):
        if '.git' in r: continue
        for f in fs:
            p = os.path.join(r, f)
            if not re.search(r'\.(psv|csv|txt|md|json|dat|tsv)$', f) or os.path.getsize(p) > 6e7: continue
            t = open(p, errors='replace').read(); nf += 1
            if re.search(r'\.(psv|csv|tsv)$', f): table(t, '|' if f.endswith('psv') else '\t' if f.endswith('tsv') else ',', 'SkyDex/' + os.path.relpath(p, SKY))
            for i in names:
                if i in t: hitn.append((i, os.path.relpath(p, SKY)))
    A = np.array(P); s = sep(A[:, 0], A[:, 1], A[:, 2]); o = np.argsort(s)[:6]; out.update(skydex_text_files=nf, positions_by_source=src, positions=len(P), nearest=[dict(sep_deg=round(float(s[i]) / 3600, 3), jd=round(A[i, 0], 2), row=N[i]) for i in o], our_image_names_found=hitn[:20])
    k = len(P) // 2; j = np.argsort(np.hypot(A[:, 1] - A[k, 1], A[:, 2] - A[k, 2]))[0]; out['control'] = 'planted: a place on our path reads %.2f arcsec' % sep(A[k, 0], *rd(CU(A[k, 0]))); return out
def jpl():
    from astropy.time import Time; out = {}; day = {}
    for m in J['times']: day.setdefault(int(m), m)
    def ask(ra, de, m, hw, grp=None):
        g = lambda v: '%s%02d-%02d-%05.2f' % ('M' if v < 0 else '', int(abs(v)), int(abs(v) * 60 % 60), abs(v) * 3600 % 60); h = ra / 15
        q = {'mpc-code': '807', 'obs-time': Time(m, format='mjd').isot[:19].replace('T', '_'), 'fov-ra-center': '%02d-%02d-%05.2f' % (int(h), int(h * 60 % 60), h * 3600 % 60), 'fov-dec-center': g(de), 'fov-ra-hwidth': hw / np.cos(np.radians(de)), 'fov-dec-hwidth': hw, 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false'}
        if grp: q['sb-group'] = grp
        for k in range(3):
            try: return json.load(urllib.request.urlopen(urllib.request.Request('https://ssd-api.jpl.nasa.gov/sb_ident.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'astro-research-client/1.0'}), timeout=100))
            except Exception as e: er = repr(e)[:120]; time.sleep(4)
        return dict(error=er)
    from concurrent.futures import ThreadPoolExecutor
    def one(m):
        ra, de = rd(CU(m + 2400000.5 + 69.2 / 86400)); r = {}
        d = ask(float(ra), float(de), m, 0.1); r = dict(place=[round(float(ra), 5), round(float(de), 5)], warning=d.get('warning'), error=d.get('error') or d.get('message'), fields=d.get('fields_second'), rows=sorted(d.get('data_second_pass', []), key=lambda x: abs(float(x[5])))[:5])   # asteroids and comets together
        return Time(m, format='mjd').iso[:16], r
    with ThreadPoolExecutor(3) as ex:
        for k, r in ex.map(one, sorted(day.values())): out[k] = r; json.dump(out, open(f'{name}_jpl.json', 'w'), indent=1, default=float); print(k, json.dumps(r), flush=True)
    return out
for w in (what,) if what != 'all' else ('itf', 'mpcorb', 'lists', 'jpl'):
    r = globals()[w](); json.dump(r, open(f'{name}_{w}.json', 'w'), indent=1, default=float); print(name, w, json.dumps(r, default=float)[:3500], flush=True)

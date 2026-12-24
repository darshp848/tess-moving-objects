"""Reverse test: run each of our ground orbits to the day each short-arc catalog object was last observed.

  python tools/k/reverse.py KNOWN_DATADIR     -> results/known-desk/reverse.json and a printed table

A catalog orbit built on a few days or weeks is good near those days and can be degrees wrong in the TESS year
(2025 MT437: 2.3 deg), so the desk's forward check cannot see it. Here the comparison is made where the catalog is good.
Catalog set: MPCORB one-opposition objects with a > 5.5 au or e >= 1 (arc given in days). Seen from the geocentre.
"""
import gzip, json, subprocess, sys, datetime as dt
from pathlib import Path
import numpy as np
from jplephem.spk import SPK
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'd'))
from kernels import K2, propagate, observe, elements_to_state, drift                    # noqa: E402

ORBITS = [  # label, git ref, file, key of the sub-dictionary, state key, epoch key, epoch is MJD
    ('S23 1-2 (729,253) peak 3', 'lead', 'results/followup/peak3_final.json', 'orbit', 'barycentric_icrf_state_au_auday', 'epoch_jd_tdb', False),
    ('S17 1-3 (956,1607)', 'archive-hunt', 'results/archive/s17_orbit8.json', None, 'state', 'epoch', False),
    ('S19 1-4 (72,1900) peak 4', 'archive-hunt', 'results/archive/peak4_orbit3.json', None, 'state', 'epoch', False),
    ('S7 1-3 (1666,1977)', 'survey-d', 'results/followup/s7_1_3_1666_1977_orbit.json', None, 'barycentric_icrf_state', 'epoch_jd_tdb', False),
    ('S6 1-4 (960,1072)', 'survey-d', 'results/followup/s6_1_4_960_1072.json', 'orbit', 'best_barycentric_icrf', 'epoch_jd_tdb', False),
    ('S19 1-2 (848,803) peak 2', 'methods', 'results/followup/peak2_years.json', 'all', 'barycentric_icrf_state', 'epoch_jd_tdb', False),
    ('S2 1-3 (1545,1356)', 'lead', 'results/followup/s2peak_orbit.json', None, 'state', 'jd', False),
    ('S11 1-4 (973,1832)', 'lead', 'results/followup/s11peak_orbit.json', None, 'barycentric_icrf_state_au_auday', 'epoch_jd_tdb', False),
    ('S17 1-4 (1315,548)', 'fable-followup-2', 'results/followup/s0017_1_4_1315_548_fit_G.json', None, 'state', 'epoch_mjd_tdb', True),
    ('control: S3 1-3 (374,1776) = 2026 XB1', 'fable-followup', 'results/followup/s0003_1_3_374_1776_orbit_F.json', None, None, None, False),
]


def load_orbit(o):
    label, ref, path, sub, sk, ek, mjd = o
    d = json.loads(subprocess.check_output(['git', '-C', str(ROOT), 'show', f'origin/{ref}:{path}']))
    if sub: d = d[sub]
    if 'fits' in d: return np.array(d['fits']['final']['s'], float), 2458396.5          # epoch given in the file's note
    if sk is None:
        sk = next(k for k in d if 'state' in k.lower()); ek = next(k for k in d if 'epoch' in k.lower()); mjd = 'mjd' in ek
    y = np.array(d[sk], float).reshape(6); ep = float(d[ek])
    if mjd or ep < 1e5: ep += 2400000.5
    return y, ep


def main(D):
    D = Path(D); B62 = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}
    rows = []
    with gzip.open(D / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1') as f:
        for l in f:
            if l.startswith('-----'): break
        for l in f:
            if len(l) < 202 or 'days' not in l[127:136]: continue
            try:
                e, a = float(l[70:79]), float(l[92:103]); last = l[194:202]
                if not (a > 5.5 or e >= 1) or e >= 1: continue
                s = l[20:25]; ep = dt.date({'I': 18, 'J': 19, 'K': 20}[s[0]] * 100 + int(s[1:3]), B62[s[3]], B62[s[4]]).toordinal() + 1721424.5
                t = dt.datetime.strptime(last, '%Y%m%d').date().toordinal() + 1721425.0
                rows.append((l[166:194].strip(), ep, t, float(l[26:35]), e, float(l[37:46]), float(l[48:57]), float(l[59:68]), a, l[127:136].strip()))
            except (ValueError, KeyError): continue
    g = lambda k: np.array([r[k] for r in rows])
    a, e, ep, tl = g(8), g(4), g(1), g(2); rad = np.radians
    Y = elements_to_state(a * (1 - e), e, rad(g(7)), rad(g(6)), rad(g(5)), ((rad(g(3)) + np.pi) % (2 * np.pi) - np.pi) / (np.sqrt(K2) / a**1.5))
    S = SPK.open(str(D / 'jpl/de440s.bsp')); AU = 149597870.7
    lo, hi = int(min(ep.min(), tl.min(), 2458000)) - 40, int(max(ep.max(), tl.max(), 2461500)) + 40
    grid0 = lo + .5; tt = grid0 + np.arange(2 * (hi - lo) + 1) * .5
    seg = lambda x, y: S[x, y].compute(tt).T / AU
    sun = seg(0, 10); emb = seg(0, 3); earth = emb + seg(3, 399)
    T = np.stack([seg(0, 1), seg(0, 2), earth, emb + seg(3, 301), *[seg(0, k) for k in (4, 5, 6, 7, 8)]], 1) - sun[:, None]
    gm = K2 / np.array([6023682.156, 408523.7187, 332946.0487, 27068703.2, 3098703.59, 1047.348625, 3497.9018, 22902.95, 19412.26])
    days = np.unique(np.round(tl - grid0).astype(int)); targets = days[::-1].copy() if False else days

    def run(Y, ep, targets):
        Y = Y.copy(); off = np.round(ep - grid0) - (ep - grid0)
        for i in range(len(Y)):
            if abs(off[i]) > 1e-9: drift(Y[i], off[i])
        return propagate(Y, ep + off, grid0, .5, T, gm, targets, np.full(len(Y), 4, np.int64))
    cat = run(Y, ep, targets)                                        # days x objects x 6, heliocentric
    ours, names = [], []
    sunv = lambda t: np.r_[S[0, 10].compute(t) / AU, (S[0, 10].compute(t + .5) - S[0, 10].compute(t - .5)) / AU]
    for o in ORBITS:
        try: y, t = load_orbit(o)
        except Exception as ex: print('SKIP', o[0], repr(ex)); continue
        ours.append((y - sunv(t), t)); names.append(o[0])
    mine = run(np.array([y for y, _ in ours]), np.array([t for _, t in ours]), targets)
    # our orbits in the frame of Han et al. 2026: barycentric, ecliptic J2000, JD 2460000.5
    import csv
    han = list(csv.DictReader(open(ROOT / 'tools/k/han_elements.csv'))); t0 = 2460000.5; k0 = int(t0 - grid0)
    st = run(np.array([y for y, _ in ours]), np.array([t for _, t in ours]), np.array([k0]))[0].astype(float)
    mu = K2 * (1 + float(sum(gm)) / K2); eps = np.radians(84381.448 / 3600); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    elements = {}
    for n, y in zip(names, st):
        b = y + sunv(grid0 + k0); x, v = R @ b[:3], R @ b[3:]; r = np.linalg.norm(x); h = np.cross(x, v); ev = np.cross(v, h) / mu - x / r
        a = 1 / (2 / r - v @ v / mu); e = np.linalg.norm(ev); i = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); q = a * (1 - e)
        near = []
        for c in han:
            di = abs(i - float(c['i'])); da = abs(a / float(c['a']) - 1); dq = abs(q - float(c['q'])) if c['q'] else None
            near.append((di + 5 * da + (dq or 0) / 5, c['name'], round(di, 2), round(float(da), 3), None if dq is None else round(float(dq), 2)))
        near.sort()
        elements[n] = dict(a=round(float(a), 3), e=round(float(e), 4), i=round(float(i), 3), q=round(float(q), 2),
                           nearest_han=dict(name=near[0][1], di_deg=near[0][2], da_frac=near[0][3], dq_au=near[0][4]),
                           agrees=[c[1] for c in near if c[2] < .3 and c[3] < .05 and (c[4] is None or c[4] < 1)])
        print('HAN', n, elements[n])
    out = {n: [] for n in names}
    for k, day in enumerate(targets):
        here = np.flatnonzero(np.round(tl - grid0).astype(int) == day); t = grid0 + day
        sb = S[0, 10].compute(t) / AU; ob = (S[0, 3].compute(t) + S[3, 399].compute(t)) / AU
        c = observe(cat[k, here].astype(float), 0., sb, ob); m = observe(mine[k].astype(float), 0., sb, ob)
        for j, n in enumerate(names):
            d = np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(c[:, :3] - m[j, :3], axis=1) / 2, 0, 1)))
            for q in np.flatnonzero(d < 1.0):
                r = rows[here[q]]
                out[n].append(dict(object=r[0], sep_arcmin=round(float(d[q]) * 60, 2), arc=r[9], last_obs=str(dt.date.fromordinal(int(r[2] - 1721425.0))),
                                   r_ours=round(float(m[j, 4]), 2), r_cat=round(float(c[q, 4]), 2), i_cat=float(r[5]), a_cat=float(r[8])))
    for n in out: out[n].sort(key=lambda v: v['sep_arcmin']); out[n] = out[n][:5]
    res = dict(han=elements, objects_compared=len(rows), made=str(dt.datetime.now(dt.timezone.utc))[:16] + ' UTC', nearest=out)
    (ROOT / 'results/known-desk/reverse.json').write_text(json.dumps(res, indent=1))
    print('compared', len(rows), 'short-arc objects')
    for n in names: print(n, '|', [(v['object'], v['sep_arcmin'], v['arc'], v['r_cat'], v['r_ours']) for v in out[n][:3]])


if __name__ == '__main__':
    main(sys.argv[1])

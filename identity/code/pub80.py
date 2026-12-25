"""Lists of others with names -> the same npz form. pub80.py OUT.npz sift|giorgi|FILE.csv (name,jd_utc,ra_deg,dec_deg,station,mag)"""
import sys, csv, glob, datetime as dt, numpy as np; from pathlib import Path; import os
D = Path(os.environ['Q_DL']); iso = lambda s: 2440587.5 + dt.datetime.fromisoformat(s.strip().replace('Z', '+00:00')).timestamp() / 86400; R = {}; AU = 149597870.7
def fl(x):
    try: return float(x)
    except (TypeError, ValueError): return np.nan
w = sys.argv[2]
if w == 'sift':
    for f in sorted(glob.glob(str(D / 'sift/x/anc/*.psv'))):
        h = None
        for l in open(f, encoding='utf8'):
            if l[0] in '#!' or not l.strip(): h = None if l[0] in '#!' else h; continue
            q = [x.strip() for x in l.rstrip('\n').split('|')]
            if 'obsTime' in q: h = q; continue
            r = dict(zip(h, q)); n = r.get('trkSub') or r.get('provID') or r['permID']; j = iso(r['obsTime']); s = [np.nan] * 3
            if r.get('pos1'): s = [float(r[f'pos{k}']) / (1 if 'AU' in (r.get('sys') or '').upper() else AU) for k in (1, 2, 3)]
            R[n, r['stn'], round(j, 6)] = (j, float(r['ra']), float(r['dec']), fl(r.get('mag')), s)
elif w == 'giorgi':
    for f in ('Table_S5_linked_detections.csv', 'Table_S4_L2_astrometry.csv'):
        for r in csv.DictReader(open(D / 'giorgi' / f)): j = float(r['mjd_mid_utc']) + 2400000.5; R[r['catalogue_name'] or r['fmg_name'], r['station'], round(j, 5)] = (j, float(r['ra_deg']), float(r['dec_deg']), fl(r['mag']), [np.nan] * 3)
else:
    for r in csv.DictReader(open(w)): j = float(r['jd_utc']); R[r['name'], r['station'] or '500', round(j, 5)] = (j, float(r['ra_deg']), float(r['dec_deg']), fl(r['mag']), [np.nan] * 3)
K = sorted(R); V = [R[k] for k in K]; nm = sorted({k[0] for k in K}); ix = {n: i for i, n in enumerate(nm)}; jd = np.array([v[0] for v in V]); g = np.array([ix[k[0]] for k in K]); st = np.array([(k[1] + '   ')[:3] for k in K]); s = np.flatnonzero(np.r_[True, (g[1:] != g[:-1]) | (st[1:] != st[:-1]) | (np.diff(jd) > .5)])
np.savez(sys.argv[1], jd=jd, ra=np.array([v[1] for v in V]), dec=np.array([v[2] for v in V]), mag=np.array([v[3] for v in V], 'f4'), sat=np.array([v[4] for v in V], 'f4'), stn=np.array([list(x.encode()) for x in st], 'u1'), key=np.zeros((len(K), 12), 'u1'), s=s, n=np.diff(np.r_[s, len(K)]), names=np.array(nm), nid=g[s]); print(w.split('/')[-1], 'names', len(nm), 'positions', len(K), 'tracklets', len(s), 'dates', jd.min(), jd.max())

"""Where were Neptune and Uranus on the detectors? (candidates for the check of the crosstalk geometry)"""
from common import *
def H(cmd, a, b):
    p = dict(format='text', COMMAND=f"'{cmd}'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'500@-95'", START_TIME=f"'JD{a:.4f}'", STOP_TIME=f"'JD{b:.4f}'", STEP_SIZE="'1h'", QUANTITIES="'1,9,20'", CSV_FORMAT='YES', ANG_FORMAT='DEG', CAL_FORMAT='JD', EXTRA_PREC='YES')
    tx = get('https://ssd.jpl.nasa.gov/api/horizons.api', params=p).text; return np.array([[float(l[0]) - 2457000, float(l[3]), float(l[4]), float(l[5])] for l in (x.split(',') for x in tx.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines())])
def one(a):
    s, cam, c = a; K = frames(s, c, cam); h = next(h for h in (head(k)[0] for k in K[len(K) // 3:]) if 'SIP' in str(h.get('CTYPE1'))); (D / f'hdr_{s}_{cam}_{c}.json').write_text(json.dumps(dict(hdr=h.tostring(sep='\n')))); return a, h
for s in map(int, sys.argv[1:] if __name__ == "__main__" else []):
    with ThreadPoolExecutor(4) as p: R = list(p.map(one, [(s, m, c) for m in (1, 2, 3, 4) for c in (1, 2, 3, 4)]))
    t0 = min(h['TSTART'] for _, h in R)
    for n, cmd in (('Neptune', '899'), ('Uranus', '799')):
        e = H(cmd, 2457000 + t0 - 8, 2457000 + t0 + 18)
        for (s_, m, c), h in R:
            w = load.get_wcs(dict(wcs=h.tostring(sep='\n'))); cv = np.array(w.all_pix2world([[1024, 1024]], 0)[0])
            if np.hypot((cv[0] - e[0, 1]) * np.cos(np.radians(cv[1])), cv[1] - e[0, 2]) > 12: continue
            xy = w.all_world2pix(e[:, 1:3], 0, quiet=True); i = (xy > 0).all(1) & (xy < 2047).all(1)
            if i.any(): print(s, m, c, n, 'V', e[0, 3], 'share', round(i.mean(), 2), xy[i][0].round(), xy[i][-1].round(), flush=True)

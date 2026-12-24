"""Session G: why does a control fail the screen? JPL Horizons place of the control (CTIO, W84) at each DECam exposure against the cloud centre and ellipse,
and the NSC DR2 single detections near the true place. batch_truth.py KEY "2018 PR175" """
import sys, pickle, requests, numpy as np
k, name = sys.argv[1], sys.argv[2]; W = '/root/work/g_b/'; S, im = pickle.load(open(W + k + '.pkl', 'rb'))
def hz(jd):
    t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND=f"'DES={name};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'W84@399'", TLIST=f"'{jd:.6f}'", QUANTITIES="'1,9'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'"), headers={'User-Agent': 'research-client'}, timeout=90).text
    v = [x.strip() for x in t.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')]; return float(v[3]), float(v[4]), v[5]
for i, mj, b, (ra, de) in im:
    a0, d0 = np.median(ra), np.median(de); cd = np.cos(np.radians(d0)); C = np.cov(np.array([(ra - a0) * cd, de - d0]) * 3600) + 4 * np.eye(2); R, D, V = hz(mj + 2400000.5); v = np.array([(R - a0) * cd, D - d0]) * 3600; chi = float(v @ np.linalg.inv(C) @ v); w = np.sqrt(np.linalg.eigvalsh(C))
    try: m = pickle.load(open(W + f'obj_{k}_{i}.pkl', 'rb'))
    except FileNotFoundError: m = None
    near = []
    for x in (m or []):
        d = np.hypot((float(x['ra']) - R) * cd, float(x['dec']) - D) * 3600
        if d < 3: near.append('%.1f" ndet %s mjd %.4f fwhm %s class %s %s' % (d, x['ndet'], float(x['mjd']), x['fwhm'][:4], x['class_star'][:4], {c: x[c + 'mag'][:5] for c in 'griz' if x[c + 'mag'] and float(x[c + 'mag']) < 50}))
    print(i, b, 'day %+.0f' % (mj - S['t0'] - 56999.5), 'JPL minus cloud centre: E %+.0f N %+.0f arcsec, chi2 %.1f (axes %.0f x %.0f), V %s' % (v[0], v[1], chi, w[1], w[0], V), '| NSC within 3":', near or ('no list' if m is None else 'none'), flush=True)

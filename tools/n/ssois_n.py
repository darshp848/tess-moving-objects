"""Worker N: which public images of any telescope cover the predicted places of the three-sector object?  Read-only list from the CADC image search by orbit (SSOIS, the route of `tools/b/README.md`).  No image is opened.
usage: python ssois_n.py STATES.npz EPH.npy OUT.csv     (both from orbit_own.py with N_EPH set)"""
import sys, csv, io, time, numpy as np, requests
z = np.load(sys.argv[1]); T = np.load(sys.argv[2]); jd, X, S = z['jd'], z['X'], z['sun']; GM = .01720209895 ** 2; c, si = np.cos(np.radians(23.4392911)), np.sin(np.radians(23.4392911)); Q = np.array([[1, 0, 0], [0, c, si], [0, -si, c]])
rows = []
for y0, y1 in ((2012, 2015), (2016, 2018), (2019, 2020), (2021, 2022), (2023, 2024), (2025, 2026)):
    i = int(np.argmin(np.abs(jd - (2451544.5 + ((y0 + y1) / 2 + .5 - 2000) * 365.25)))); p = Q @ (X[i, :3] - S[i]); v = Q @ (X[i, 3:] - (S[i + 1] - S[i - 1]) / (jd[i + 1] - jd[i - 1]))
    r = np.linalg.norm(p); h = np.cross(p, v); e = np.cross(v, h) / GM - p / r; ec = np.linalg.norm(e); a = 1 / (2 / r - v @ v / GM); n = np.array([-h[1], h[0], 0]); w = np.degrees(np.arccos(n @ e / np.linalg.norm(n) / ec)); w = w if e[2] >= 0 else 360 - w; E = np.arctan2(p @ v / np.sqrt(GM * a), 1 - r / a); M = np.degrees(E - ec * np.sin(E))
    q = dict(lang='en', search='orbel', epoch=f'{jd[i] - 0:.5f}', a=f'{a:.7f}', e=f'{ec:.7f}', i=f'{np.degrees(np.arccos(h[2] / np.linalg.norm(h))):.6f}', longi=f'{np.degrees(np.arctan2(h[0], -h[1])) % 360:.6f}', peri=f'{w:.6f}', anom=f'{M:.6f}', epoch1=f'{y0} 01 01', epoch2=f'{y1} 12 31', eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
    for k in range(3):
        try:
            R = requests.get('https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl', params=q, timeout=(15, 80), headers={'User-Agent': 'python-requests'})
            if R.text.startswith('Image'): L = list(csv.DictReader(io.StringIO(R.text), delimiter='\t')); print(y0, y1, len(L), 'images', flush=True); rows += L; break
            print(y0, 'answer', R.text[:160].replace(chr(10), ' '), flush=True); time.sleep(3)
        except Exception as x: print(y0, type(x).__name__, flush=True); time.sleep(3)
if rows: w = csv.DictWriter(open(sys.argv[3], 'w'), list(rows[0]), extrasaction='ignore'); w.writeheader(); w.writerows(rows); print(list(rows[0]))

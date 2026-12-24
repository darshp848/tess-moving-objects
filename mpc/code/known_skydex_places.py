"""SkyDex files: any RA, Dec pair within 0.02 deg of one of our listed places? TEST: GCT-type place given on the command line is found too."""
import sys, re, glob, os, csv, numpy as np
from known_skydex import S, KW
P = [(o + ' ' + r['approx_utc'], float(r['ra_approx']), float(r['dec_approx'])) for o in ('A2', 'A13', 'A14') for r in csv.DictReader(open(f'mpc/inputs/{o}_exposures.csv'))]; P.append(('TEST', float(sys.argv[3]), float(sys.argv[4]))); A = np.array([p[1:] for p in P])
F = [f for f in glob.glob(S + '**/*', recursive=True) if re.search(r'\.(csv|json|md|psv|tsv|txt|dat)$', f) and KW.search(f[len(S):]) and os.path.isfile(f) and os.path.getsize(f) < 30e6]; F = sorted(F, key=os.path.getsize)[int(sys.argv[1])::int(sys.argv[2])]; num = re.compile(rb'(?<![\d.\w])[-+]?\d{1,3}\.\d{3,}'); sx = re.compile(rb'(?<!\d)(\d\d)[ :h](\d\d)[ :m](\d\d(?:\.\d+)?)[s|, ]*\+(\d\d)[ :d](\d\d)[ :m](\d\d(?:\.\d+)?)')
for f in F:
    b = open(f, 'rb').read(); v = np.array([float(x) for x in num.findall(b)] or [0.]); hit = set()
    for k in (1, 2, 3):
        if len(v) > k:
            i = np.flatnonzero((v[k:] > 15) & (v[k:] < 50)); x, y = v[:-k][i], v[k:][i]
            for (n, a, d) in P: 
                if ((abs(x - a) < .02) & (abs(y - d) < .02)).any(): hit.add(n)
    for m in sx.findall(b):
        a0, d0 = 15 * (float(m[0]) + float(m[1]) / 60 + float(m[2]) / 3600), float(m[3]) + float(m[4]) / 60 + float(m[5]) / 3600
        for n, a, d in P:
            if abs(a0 - a) < .02 and abs(d0 - d) < .02: hit.add(n)
    if hit: print(sorted(hit), f[len(S):], flush=True)
print('files', len(F))

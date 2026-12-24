"""SkyDex (clone of 24 December 2026): any 14-line window or table row with our inclination and node, or our i, a and e? Any row with a place near our track? Test: GCT0001-like known row."""
import os, re, sys, glob, json, numpy as np; from multiprocessing import Pool
S = '/home/user/macrogrants/skydex/'; num = re.compile(rb'(?<![\d.\w])-?\d{1,3}\.\d+')
KW = re.compile(r'tno|centaur|kbo|neptun|gct|dtn|pbt|sedn|plutin|dwarf-planet|kuiper|p9c|planet-nine|planet-9|tess|outer-solar|distant|trojan|decam|nsc|minor-planet|mpc|archival|itf|astrometry|dso0|sky-hunt|link|scattered|detached|asteroid|comet|orbit|mover|moving', re.I)
OBJ = {'A2': (38.720, 218.552, (32.8, 34.0), .364), 'A13': (19.108, 27.358, (68.0, 70.2), .5352), 'A14': (24.885, 25.604, (26.4, 27.3), .4456)}
OBJ['TEST'] = tuple(json.loads(os.environ.get('TEST', '[1,1,[1,1],1]')))
def look(f):
    try: b = open(f, 'rb').read()
    except OSError: return f, None
    L = b.split(b'\n'); out = []
    if f.endswith('.json'): W = [b' '.join(L[i:i + 24]) for i in range(0, len(L), 10)]
    else: W = L
    if f.endswith('.json') and len(L) < 4: W = [b[i:i + 1500] for i in range(0, len(b), 700)]
    for w in W:
        if len(w) > 60000: continue
        q = np.array([float(v) for v in num.findall(w)])
        if len(q) < 3: continue
        for o, (i, N, a, e) in OBJ.items():
            if (abs(q - i) < .3).any() and ((abs(q - N) < .5).any() and ((q > a[0]) & (q < a[1])).any() or ((q > a[0]) & (q < a[1])).any() and (abs(q - e) < .02).any()): out.append((o, w[:260].decode('utf8', 'replace')))
    return f, out
if __name__ == '__main__':
    F = [f for f in glob.glob(S + '**/*', recursive=True) if re.search(r'\.(csv|json|md|psv|tsv|txt|dat)$', f) and KW.search(f[len(S):]) and os.path.isfile(f) and os.path.getsize(f) < 30e6]; k, n = int(sys.argv[1]), int(sys.argv[2]); F = sorted(F, key=os.path.getsize)[k::n]; bad = 0
    for f in F:
        _, r = look(f); bad += r is None
        for o, w in (r or [])[:4]: print(o, f[len(S):], '|', w, flush=True)
    print('part', k, 'files', len(F), 'not read', bad)

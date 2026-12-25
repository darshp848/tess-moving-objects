"""ZTF lists for many signals: python lists.py DAYS C16 C33 ... -> $S/ztf/lists/<no>_<days>.json"""
import sys, os, json, time, collections, numpy as np, cloud, zl
D = int(sys.argv[1]); P = os.environ['S'] + '/ztf/lists/'
for no in __import__('itertools').chain(sys.argv[2:]):
    f = f'{P}{no}_{D}.json'
    if os.path.exists(f): continue
    t0 = time.time(); C = cloud.Cloud(no, n=3000) if no[0] == 'C' else __import__('controls').make(no)
    try: L = zl.list_(C, D, step=8.)
    except Exception as e: print(no, 'FAILED', e, flush=True); continue
    json.dump(L, open(f, 'w')); g = [r for r in L if r['info'] < 33554432]; sg = []
    for d in (-D, -D / 2, 0, D / 2, D): _, _, x, y = zl.mid(C, C.mjd0 + d); sg.append('%dx%d' % (np.ptp(np.percentile(x, [.5, 99.5])), np.ptp(np.percentile(y, [.5, 99.5]))))
    print(no, 'V%.1f' % C.o['V'], '%.0fs' % (time.time() - t0), 'listed', len(L), 'good', len(g), dict(collections.Counter(r['f'] for r in g)), 'nights', len({int(r['t']) for r in g}), 'mlim', np.round(np.percentile([r['mlim'] for r in g] or [0], [10, 50, 90]), 1).tolist(), 'range99', sg, flush=True)

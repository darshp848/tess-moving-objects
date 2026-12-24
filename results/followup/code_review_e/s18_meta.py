import sys, json, numpy as np; sys.path.insert(0, '/root/work/rev'); import s18_list as Z
a, b = float(sys.argv[1]), float(sys.argv[2]); R = json.load(open('/root/work/rev/s18_rows.json'))['rows']; R = [r for r in R if a < float(r['obsjd']) - 2400000.5 <= b]
seen = set(); R = [r for r in R if not (r['filefracday'] + r['ccdid'] + r['qid'] in seen or seen.add(r['filefracday'] + r['ccdid'] + r['qid']))]
mj = np.array([float(r['obsjd']) - 2400000.5 + float(r['exptime']) / 2 / 86400 for r in R]); ra, de, _ = Z.place(mj)
json.dump([dict(r, mjd=float(m), pra=float(x), pde=float(y)) for r, m, x, y in zip(R, mj, ra, de)], open(f'/root/work/rev/s18_meta_{int(a)}_{int(b)}.json', 'w')); print(len(R))

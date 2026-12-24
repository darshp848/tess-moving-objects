"""Downloads for RULES-LINKS-ZTF: lists of both seasons, then the cutouts of the season with more images. batch_dl.py LINK..."""
import sys, json, time, ztf
for g in sys.argv[1:]:
    n = {}
    for s in ('1', '2'):
        f = ztf.W / f'{g}_{s}_list.json'
        if not f.exists(): ztf.lister(g, s)
        n[s] = len(json.load(open(f))['rows'])
    s = max(n, key=n.get); print(g, n, 'season', s, flush=True)
    if n[s] < 15: continue
    for _ in range(8):
        left = ztf.cut(g, s, 400)
        if left == 0: break
    if left: print(g, 'given up,', left, 'images missing', flush=True); continue
    (ztf.W / f'{g}_ready.json').write_text(json.dumps(dict(season=int(s), n=n)))

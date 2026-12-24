"""Summary of the SSOIS lists made with the final orbits. python ssoissum.py DIR NAME"""
import sys, glob, csv, collections; from astropy.time import Time
d, nm = sys.argv[1:3]; G = collections.defaultdict(list); seen = set()
for f in sorted(glob.glob(f'{d}/{nm}_*.tsv')):
    for r in csv.DictReader(open(f), delimiter='\t'):
        if r['Image'] in seen: continue
        seen.add(r['Image']); G[r['Telescope/Instrument']].append((float(r['MJD']), r['Filter'], r['Exptime'], r['Image'], r['Image_target']))
for k, v in sorted(G.items(), key=lambda z: -len(z[1])):
    v.sort(); n = {int(x[0] + .4) for x in v}; print(f'## {k}: {len(v)} images, {len(n)} nights, {Time(v[0][0], format="mjd").iso[:10]} to {Time(v[-1][0], format="mjd").iso[:10]}')
    if len(v) <= 40 or 'DECam' in k:
        for x in v[:70]: print('   ', Time(x[0], format='mjd').iso[:16], x[1], x[2], x[3], x[4][:20])

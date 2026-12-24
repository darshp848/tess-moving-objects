"""see.py CLOUD KEY: every source of S/N >= 3.5 in the region of one exposure, passing or not, with the other nights"""
import sys, resource, numpy as np, pa
L = pa.Look(sys.argv[2], cloud=sys.argv[1], minax=1.); rows = [q for c in L.C for q in L.sources(c, 3.5) if L.chi(q['e'], q['n']) < 12]
for q in sorted(rows, key=lambda q: L.chi(q['e'], q['n'])): j = L.judge(q); print('  E %.2f N %.2f chi2 %.2f S/N %.1f mag %.2f width %.2f flag %d cat %.1f RA %.6f Dec %.6f %s' % (q['e'], q['n'], L.chi(q['e'], q['n']), q['sn'], q['mag'], q['w'], q['flag'], j['cat'], q['ra'], q['dec'], j['why'] or 'PASS'), L.others_at(q))
print('  peak memory %.0f MB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))

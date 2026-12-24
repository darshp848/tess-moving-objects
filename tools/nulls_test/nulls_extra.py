"""After the rules' tests, chosen after a look: (a) reversed peaks that fail the cuts, (b) A1 with the star fit of the first run (no premask)."""
import sys; sys.argv=['x','extra']
exec(open('../nulls_run.py').read())
for n,key in (('s1','S1_rev_failed_cuts'),('s23a','S23_rev_failed_cuts')):
    F,P=strip(n); a,b=F.rows
    for i,h in enumerate(sorted([h for h in P['rev'] if a<=h['y']<b and not h.get('good')],key=lambda h:-h['z'])[:2]): claim(f'{key}_{i}_x{h["x"]:.0f}_y{h["y"]:.0f}',n,h,-1)
if Path('data/s23old/done').exists():
    REC['s23old']=REC['s23a']; claim('A1_S23_old_starfit','s23old',near('s23old',729.4,253.2),n_best=0)

"""Orbits in the lists of others against A36, same limits as elements.py, with a planted row. elem2.py ORB SKYDEX_ORB.csv OPENRSI_DIR OUT"""
import sys,csv,json
src=open(sys.path[0]+'/elements.py').read().split("\nfor f in ('MPCORB")[0]; a=sys.argv[1:]; sys.argv=['x',a[0],'','','','']; exec(src)
g=lambda s: float(s) if s not in ('',None) else None
run('SkyDex',[(r['name'],g(r['a']),g(r['e']),g(r['i']),g(r['node'])) for r in csv.DictReader(open(a[1]))])
run('OpenRSI candidates',[(r['id'],g(r['a_au']),g(r['e']),g(r['i_deg']),g(r['node_deg'])) for r in csv.DictReader(open(a[2]+'/candidates.csv'))])
run('OpenRSI Rubin',[(r['rubin_id'],g(r['multi_year_a_au'] or r['a_au']),g(r['multi_year_e'] or r['e']),g(r['i_deg']),g(r['node_deg'])) for r in csv.DictReader(open(a[2]+'/rubin_bodies.csv'))])
json.dump(out,open(a[3],'w'),indent=1)

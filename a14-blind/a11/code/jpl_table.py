"""JPL small-body database: the classes of RULES.md (a over 5.5 au, q over 4.5 au, e of 1 or more, all comets) -> csv for screen_orb.py.  jpl_table.py OUT.csv"""
import requests, csv, json, sys, time
F = 'full_name,kind,epoch,e,a,q,i,om,w,tp,ma,first_obs,last_obs,condition_code,data_arc'; R = {}; f = F.split(',')
for nm, p in (('a', {'sb-cdata': '{"AND":["a|GT|5.5"]}'}), ('q', {'sb-cdata': '{"AND":["q|GT|4.5"]}'}), ('e', {'sb-cdata': '{"AND":["e|GE|1"]}'}), ('comets', {'sb-kind': 'c'})):
    r = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params=dict(fields=F, **{'full-prec': 'true'}, **p), headers={'User-Agent': 'research-client'}, timeout=600); r.raise_for_status(); d = r.json(); f = d['fields']; print(nm, d['count'], flush=True); time.sleep(2)
    for x in d['data']: R[x[f.index('full_name')].strip()] = x
with open(sys.argv[1], 'w', newline='') as h: w = csv.writer(h); w.writerow(f); w.writerows(R.values())
print('objects', len(R))

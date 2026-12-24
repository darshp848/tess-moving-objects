import json; from collections import defaultdict
al=json.load(open('lco_all.json')); g=defaultdict(list)
for x in al:
    if x['instrument_id'].startswith('en') : continue
    g[(x['observation_day'],x['site_id'],x['telescope_id'],x['instrument_id'],x['primary_optical_element'],x['exposure_time'],x['reduction_level'],x['target_name'],x['public_date'][:10])].append(x['basename'])
for k,v in sorted(g.items()): print(k,len(v),min(v),max(v))

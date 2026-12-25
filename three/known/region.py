"""Size of the error region of our place at about ten dates. region.py ORBITS.json OUT.json. Limit of the position screen: 30 arcsec + 5 S, S = 3 x the long 1-sigma axis."""
import sys, json, numpy as np; from mine import ours
O = json.load(open(sys.argv[1])); out = {}
for k, o in O.items():
    out[k] = {}
    for y in (1950, 1960, 1970, 1980, 1990, 2000, 2005, 2010, 2014, 2017, 2019, 2021, 2023, 2025, 2026.98):
        q = ours.place(o, 2451545 + (y - 2000) * 365.25)[0]; S = 3 * q['long']; out[k][str(y)] = dict(ra=round(q['ra'], 3), dec=round(q['dec'], 3), long_1sigma_arcsec=round(q['long'], 2), short_1sigma_arcsec=round(q['short'], 2), angle_deg=round(q['pa']), r_au=round(q['r'], 1), delta_au=round(q['delta'], 1), limit_arcsec=round(30 + 5 * S, 1), tested_by_first_screen=S < 3600)
        print(k, y, out[k][str(y)])
json.dump(out, open(sys.argv[2], 'w'), indent=0)

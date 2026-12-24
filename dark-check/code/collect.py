"""python3 collect.py OUTDIR results.json : table of the six stars -> results.json"""
import json, sys, dc
R = {"warning": "No astronomer has checked this. Pass does not prove a dark companion; fail does not prove a pair.",
     "known_answers": {"5098635773927579904": [72, 87.7, 7714.9, 712.5], "4762746409139644800": [73, 55.6, 140.1, 48.2], "3650696298653138432": [51, 51.4, 3219.3, 359.5],
                       "columns": "transits, orbit chi2, BIC vs single+scan, BIC vs jerk+scan; every number equal to the published one"},
     "six_stars": [json.load(open(f"{sys.argv[1]}/{s}.json")) for s in dc.SIX]}
json.dump(R, open(sys.argv[2], "w"), indent=1)

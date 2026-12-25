"""A33, 1 August 2014, DECam r (chips N19 and neighbours of the Legacy Surveys): place from the orbit that includes the source of 20 February 2017. Prints the place only with 'place'; with 'look' the sum along the line."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import imgs, tie, ours, path; from astropy.time import Time; import three_test as tt
S = os.environ['S']; o = json.load(open(S + '/q/a33joint.json')); L = [q for q in json.load(open(S + '/q/ccd11.json')) if q['obj'] == 'A33' and int(q['mjd']) == 56870]; J = json.load(open('../positions.json')); H, _ = path.H0('A33', o, J)
E = sorted({(q['expnum'], q['mjd'], q['exptime'], q['zpt'], q['ccd']) for q in L}); Q = path.geom(o, [e[1] + e[2] / 172800 + 2400000.5 for e in E], 'W84')
for e, q in zip(E, Q): print(e, 'place %.6f %.6f 1 sigma %.2f x %.2f pa %.0f expected r %.2f' % (q['ra'], q['dec'], q['long'], q['short'], q['pa'], H + q['dm']))

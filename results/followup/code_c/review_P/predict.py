import json, sys, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_c/review_P')
import eph
W = '/home/user/work/fu_review/'
d = json.load(open(W + 'input.json'))
obs = [eph.site_bary(x['mjd']) for x in d['images']]
pl = eph.places(d['state'], d['epoch'], obs)
# geocentric for comparison of parallax size
for x, p in zip(d['images'], pl):
    x['ra_pred'], x['dec_pred'], x['delta'] = p
    print(x['image'], x['chip'], x['band'], '%.6f %.6f %.6f %.3f' % (x['mjd'], p[0], p[1], p[2]))
json.dump(d, open(W + 'pred.json', 'w'), indent=0)

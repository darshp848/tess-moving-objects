import json, os, sys, numpy as np, glist, orbfit; from astropy.time import Time
no = sys.argv[1]; S = os.environ['S']; O = [(*q, 'g96') for q in json.load(open(f'{S}/g96/{no}_obs.json'))]; C = glist.make(no, n=4000); f = orbfit.fit(C, O)
for d in sys.argv[2:]:
    m = Time(d).mjd; w = orbfit.where(f, [m], [None], n=1500)[0]; print(d, '%.5f %.5f' % w[:2], 'error %.0f x %.0f arcsec' % w[2:4])

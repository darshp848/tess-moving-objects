"""Link the measured Chiron tracks and compare them with JPL. Usage: test_chiron.py t42.json t43.json t70.json"""
import itertools, json, sys, numpy as np, ephem, link
T = [json.load(open(f)) for f in sys.argv[1:]]
for t in T:
    d = []
    for p in t["points"]:
        r = ephem.horizons("2060;", EPHEM_TYPE="OBSERVER", CENTER="500@-95", TLIST=str(p[0]), QUANTITIES="1",
                           ANG_FORMAT="DEG", CAL_FORMAT="JD", TIME_TYPE="TT", EXTRA_PREC="YES")[0]
        d.append([round((p[1] - float(r[3])) * 3600 * np.cos(np.radians(p[2])), 1), round((p[2] - float(r[4])) * 3600, 1)])
    print(t["id"], "measured minus JPL, arcsec:", d)
for n in (2, 3):
    for c in itertools.combinations(T, n):
        f = link.fit(list(c))
        print(" + ".join(t["id"] for t in c), link.verdict(f), {k: round(f[k], 3) for k in ("chi2", "dof", "prob", "r", "sigma_r", "a", "e", "i")})

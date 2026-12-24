"""Accuracy check: fit JPL Horizons positions (seen from TESS) in two sectors with 0.1 arcsec errors."""
import json, sys, numpy as np, ephem, link
WIN = {10: (2458569.5, 2458595.5), 19: (2458816, 2458841), 23: (2458930, 2458954), 37: (2459308, 2459332), 42: (2459447.5, 2459472.5),
       43: (2459474, 2459498), 50: (2459665, 2459691), 60: (2459937, 2459962), 70: (2460208, 2460232), 86: (2460637, 2460662)}


def pts(name, s, sig, n=5):
    a, b = WIN[s]
    r = ephem.horizons(name + ";", EPHEM_TYPE="OBSERVER", CENTER="500@-95", START_TIME=f"JD{a}", STOP_TIME=f"JD{b}", STEP_SIZE=str(n - 1),
                       QUANTITIES="1", ANG_FORMAT="DEG", CAL_FORMAT="JD", TIME_TYPE="TT", EXTRA_PREC="YES")
    return dict(id=name, sector=s, points=[[float(x[0]), float(x[3]), float(x[4]), sig] for x in r])


if __name__ == "__main__":
    for n, ss in [("2060", (42, 43)), ("2060", (42, 70)), ("54598", (19, 60)), ("54598", (19, 86)), ("10199", (10, 37)), ("136472", (23, 50))]:
        x = [pts(n, s, .1) for s in ss]
        D = link.Data(x); f = link.fit(x)
        print(json.dumps(dict(object=n, sectors=ss, worst_residual_arcsec=round(float(abs(D.white(D.pred(np.array(f["par"])) - D.Y)).max() * .1), 4),
              verdict=link.verdict(f), **{k: round(f[k], 3) for k in ("r", "a", "e", "i")})), flush=True)

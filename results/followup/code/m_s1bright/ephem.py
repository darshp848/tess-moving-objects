"""TESS and perturber positions on a fixed grid (barycentric ICRF, AU, days, JD TDB).

Sources: JPL Horizons vectors for TESS relative to Earth's centre (2 h steps, Hermite
interpolation) and JPL DE440s for the Sun and planets. Both are cached in work/linkcache.
"""
import json, os, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

CACHE = Path(os.environ.get("LINK_CACHE", Path(__file__).resolve().parents[2] / "work" / "linkcache"))
AU = 149597870.7
T0, T1 = 2458319.5, 2461770.5          # 2018-07-20 to 2027-12-31
DE_URL = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp"
GM_SUN = 0.00029591220828411951
# Sun (with the inner planets added), Jupiter, Saturn, Uranus, Neptune: mass / Sun
MASS = np.array([1 + 1 / 6023600 + 1 / 408523.71 + 1 / 328900.56 + 1 / 3098708,
                 1 / 1047.3486, 1 / 3497.898, 1 / 22902.98, 1 / 19412.24])


def horizons(command, **kw):
    q = dict(format="json", COMMAND=f"'{command}'", OBJ_DATA="NO", MAKE_EPHEM="YES", CSV_FORMAT="YES")
    q.update({k: f"'{v}'" for k, v in kw.items()})
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q)
    for k in range(5):
        try:
            r = json.load(urllib.request.urlopen(url, timeout=90))["result"]
            break
        except Exception:
            if k == 4:
                raise
            time.sleep(2 ** k)
    if "$$SOE" not in r:
        raise RuntimeError(r[-600:])
    return [x.split(",") for x in r.split("$$SOE")[1].split("$$EOE")[0].strip().split("\n")]


def _tess():
    f = CACHE / "tess_geo.npy"
    if not f.exists():
        out, step = [], 365
        for a in np.arange(T0, T1, step):
            rows = horizons("-95", EPHEM_TYPE="VECTORS", CENTER="500@399", START_TIME=f"JD{a}",
                            STOP_TIME=f"JD{min(a + step, T1)}", STEP_SIZE="2h", VEC_TABLE="2",
                            REF_PLANE="FRAME", OUT_UNITS="AU-D")
            out += [[float(r[0])] + [float(v) for v in r[2:8]] for r in rows]
        a = np.array(out)
        np.save(f, a[np.unique(np.round(a[:, 0] * 12), return_index=True)[1]])
    return np.load(f)


def _planets():
    f = CACHE / "planets.npz"
    if not f.exists():
        from jplephem.spk import SPK
        b = CACHE / "de440s.bsp"
        if not b.exists():
            req = urllib.request.urlopen(DE_URL, timeout=120)
            b.write_bytes(req.read())
        k = SPK.open(b); global T0; T00, T0 = T0, 2455197.5
        t = np.arange(T0 - 60, T1 + 60, 1.0)          # 1 d grid; the integrator uses 2 d steps
        P = np.stack([k[0, i].compute(t).T for i in (10, 5, 6, 7, 8)], 1) / AU
        te = np.arange(T0, T1 + .1, 0.25); T0 = T00
        p1, v1 = k[0, 3].compute_and_differentiate(te)
        p2, v2 = k[3, 399].compute_and_differentiate(te)
        np.savez(f, t=t, P=P, te=te, E=(p1 + p2).T / AU, VE=(v1 + v2).T / AU)
    return dict(np.load(f))


def hermite(t, tg, x, v):
    i = np.clip(np.searchsorted(tg, t, side="right") - 1, 0, len(tg) - 2)
    h = (tg[i + 1] - tg[i])[:, None]
    s = (np.asarray(t) - tg[i])[:, None] / h
    return ((1 + 2 * s) * (1 - s) ** 2 * x[i] + s * (1 - s) ** 2 * h * v[i]
            + s * s * (3 - 2 * s) * x[i + 1] + s * s * (s - 1) * h * v[i + 1])


CACHE.mkdir(parents=True, exist_ok=True)
_pl, _te = _planets(), _tess()
PT, PP = _pl["t"], _pl["P"]


def earth(t):
    return hermite(np.atleast_1d(np.asarray(t, float)), _pl["te"], _pl["E"], _pl["VE"])


def tess(t):
    """TESS position, AU, barycentric ICRF."""
    t = np.atleast_1d(np.asarray(t, float))
    if t.min() < _te[0, 0] or t.max() > _te[-1, 0]:
        raise ValueError("time outside the TESS ephemeris table")
    return earth(t) + hermite(t, _te[:, 0], _te[:, 1:4], _te[:, 4:7])

"""Simulated test of link.py: how often right pairs link and wrong pairs link by chance.

Objects: bound random orbits, 6.5-35 au, e < 0.7, seen by TESS near opposition inside one
12 x 12 deg field. Right pair: the same object in two sectors. Wrong pair: a different object in
the second sector, inside a 12 x 12 deg field that also holds the first object at that time. Wrong tracks therefore move like real objects,
which is harder to reject than random detector tracks.
Usage: test_pairs.py N > out.json   (N pairs per case, 4 processes)
"""
import json, sys, time
from multiprocessing import Pool
import numpy as np
import ephem, link

BASE = 2458830.0                                      # mid Sector 19
GAPS = {"27 d": 27.0, "2 yr": 735.0, "5 yr": 1830.0}
KINDS = {"5 points, 6 arcsec": ("points", 6.0), "line, 5 arcsec, 0.7 arcsec/d": ("line", 5.0)}
HALF = 11.5                                           # days either side of mid sector


def antisun(t):
    k = int(round(t - link.PT[0]))
    v = ephem.earth([t])[0] - link.PP[k, 0]
    return v / np.linalg.norm(v)


def random_object(rng, t, field):
    """Random bound orbit whose direction from TESS at t lies in the field (frame rows e, n, los)."""
    while True:
        a, b = rng.uniform(-.105, .105, 2)
        r = np.exp(rng.uniform(np.log(6.5), np.log(35)))
        x = ephem.tess([t])[0] + (r - 1) * (a * field[0] + b * field[1] + field[2])
        sun = link.PP[int(round(t - link.PT[0])), 0]
        d = x - sun; R = np.linalg.norm(d)
        s = np.sqrt(link.GM / R) * rng.uniform(.55, 1.3)
        w = rng.normal(size=3); w -= w @ d / R ** 2 * d; w /= np.linalg.norm(w)
        # mostly prograde, inclination spread about 25 deg
        pole = np.array([0, -np.sin(np.radians(23.44)), np.cos(np.radians(23.44))])
        w = np.cross(pole, d / R) + rng.normal(0, .35) * pole; w -= w @ d / R ** 2 * d; w /= np.linalg.norm(w)
        rad = rng.normal(0, .25)
        v = s * (w + rad * d / R)
        E = v @ v / 2 - link.GM / R
        if E >= 0:
            continue
        h = np.cross(d, v); e = np.linalg.norm(np.cross(v, h) / link.GM - d / R)
        if e < .7:
            return x, v


def observe(x, v, t, tmid, kind, sig, rng):
    ts = np.linspace(tmid - HALF, tmid + HALF, 5 if kind == "points" else link.NLINE)
    ts += .013
    obs = ephem.tess(ts); te = ts.copy()
    t0 = float(np.round(t - link.PT[0]) + link.PT[0])
    for _ in range(3):
        X = link.propagate(x, v, t0, te, link.PT[0], link.PP, link.MASS)[:, :3]; D = X - obs
        te = ts - np.linalg.norm(D, axis=1) / link.C
    u = D / np.linalg.norm(D, axis=1)[:, None]
    ra = np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360; de = np.degrees(np.arcsin(u[:, 2]))
    if kind == "points":
        ra = ra + rng.normal(0, sig, 5) / 3600 / np.cos(np.radians(de)); de = de + rng.normal(0, sig, 5) / 3600
        return {"id": "", "points": [[a, b, c, sig] for a, b, c in zip(ts, ra, de)]}
    m = len(ts) // 2; F = link.frame_at(ra[m], de[m]); c = u @ F[2]
    y = np.stack([u @ F[0] / c, u @ F[1] / c], 1) * link.AS
    k = np.polyfit(ts - ts.mean(), y, 1)
    p, r = k[1] + rng.normal(0, sig, 2), k[0] + rng.normal(0, .7, 2)
    w = F[2] + p[0] / link.AS * F[0] + p[1] / link.AS * F[1]; w /= np.linalg.norm(w)
    return {"id": "", "line": dict(start=ts[0], stop=ts[-1], ra=np.degrees(np.arctan2(w[1], w[0])) % 360,
            dec=np.degrees(np.arcsin(w[2])), rate_ra=r[0], rate_dec=r[1], sigma_pos=sig, sigma_rate=.7)}


def rate(tr):
    if "line" in tr:
        return np.hypot(tr["line"]["rate_ra"], tr["line"]["rate_dec"]) / 21
    q = np.array(tr["points"]); d = q[-1] - q[0]
    return np.hypot(d[1] * np.cos(np.radians(q[0, 2])), d[2]) * 3600 / d[0] / 21


def one(job):
    seed, gname, kname, wrong = job
    rng = np.random.default_rng(seed); kind, sig = KINDS[kname]; gap = GAPS[gname]
    n = antisun(BASE + (13 if gap < 100 else 0)); lat = np.radians(rng.choice([-1, 1]) * rng.uniform(6, 30))
    pole = np.array([0, -np.sin(np.radians(23.44)), np.cos(np.radians(23.44))])
    n = np.cos(lat) * n + np.sin(lat) * pole
    f = link.frame_at(np.degrees(np.arctan2(n[1], n[0])), np.degrees(np.arcsin(n[2] / np.linalg.norm(n))))
    x, v = random_object(rng, BASE, f)
    a = observe(x, v, BASE, BASE, kind, sig, rng); tb = BASE + gap
    if wrong:                       # field B is where the first object really is at that time
        g = observe(x, v, BASE, tb, "points", 0.0, rng)["points"][2]; da, dd = rng.uniform(-6, 6, 2)
        f = link.frame_at(g[1] + da / np.cos(np.radians(g[2])), g[2] + dd)
        x, v = random_object(rng, tb, f); b = observe(x, v, tb, tb, kind, sig, rng)
    else:
        b = observe(x, v, BASE, tb, kind, sig, rng)
    q = link.fit([a, b])
    return dict(gap=gname, kind=kname, wrong=wrong, verdict=link.verdict(q), chi2=q and q["chi2"],
                r=q and q["r"], e=q and q["e"], true_r=float(np.linalg.norm(x)), pxday=float(rate(a)))


if __name__ == "__main__":
    n = int(sys.argv[1]); nr = max(50, n // 10)
    jobs = [(i + 100000 * j, g, k, w)
            for j, (g, k, w) in enumerate((g, k, w) for g in GAPS for k in KINDS for w in (False, True))
            for i in range(n if w else nr)]
    t = time.time()
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as p:
        R = p.map(one, jobs, chunksize=10)
    out = []
    for g in GAPS:
        for k in KINDS:
            for w in (False, True):
                q = [r for r in R if (r["gap"], r["kind"], r["wrong"]) == (g, k, w)]
                s = dict(gap=g, kind=k, pair="wrong" if w else "right", n=len(q), linked=sum(r["verdict"] == "LINK" for r in q))
                s["other"] = {v: sum(r["verdict"] == v for r in q) for v in sorted({r["verdict"] for r in q}) if v != "LINK"}
                if not w:
                    s["median_abs_r_error_au"] = float(np.median([abs(r["r"] - r["true_r"]) for r in q if r["verdict"] == "LINK"]))
                out.append(s)
    json.dump(dict(seconds=time.time() - t, cases=out), sys.stdout, indent=1)

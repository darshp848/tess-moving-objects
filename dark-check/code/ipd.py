"""python3 ipd.py ids.txt CACHEDIR out.json [NSLICE] : image-shape columns of the 17 stars against matched controls (public ESA TAP).
Controls come from random patches of sky and are matched here; calm stars are thinned to 1 in 20."""
import csv, io, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
U = "https://gea.esac.esa.int/tap-server/tap/async"
COL = "source_id,phot_g_mean_mag,bp_rp,parallax,ruwe,ipd_gof_harmonic_amplitude,ipd_frac_multi_peak"
K = COL.split(",")


def job(s):
    """One anonymous asynchronous job: submit, look every 8 s, fetch."""
    r = urllib.request.urlopen(U, urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", PHASE="RUN", QUERY=s)).encode(), timeout=60)
    u = r.geturl(); t = time.time()
    while time.time() - t < 900:
        time.sleep(8); p = urllib.request.urlopen(u + "/phase", timeout=60).read().decode().strip()
        if p == "COMPLETED": return urllib.request.urlopen(u + "/results/result", timeout=120).read().decode()
        if p in ("ERROR", "ABORTED"): raise RuntimeError(p + urllib.request.urlopen(u + "/error", timeout=60).read().decode()[-200:])
    raise RuntimeError("not finished in 15 min")


def q(s, name, cache):
    fn = f"{cache}/{name}.csv"
    for k in range(5):
        if not os.path.exists(fn):
            try:
                t = time.time(); r = job(s); open(fn, "w").write(r); print(name, r.count("\n") - 1, round(time.time() - t, 1), "s", flush=True)
            except Exception as e:
                print(name, "retry", k, str(e)[:200], flush=True); time.sleep(20 * (k + 1)); continue
        return [{a: (x[a] if a == "source_id" else float(x[a]) if x[a] else np.nan) for a in K} for x in csv.DictReader(open(fn))]
    return []


def main(ids, cache, outf, ns=120):
    os.makedirs(cache, exist_ok=True)
    S = q(f"SELECT {COL} FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(open(ids).read().split())})", "stars", cache)
    box = lambda s: (s["phot_g_mean_mag"], s["bp_rp"], s["parallax"])
    # sky-scattered controls: random level-5 HEALPix pixels (3.4 sq deg each); source_id starts with the pixel number
    pix = np.random.default_rng(17).permutation(12 * 4**5); size = 2**35 * 4**7
    where = "phot_g_mean_mag BETWEEN 12.5 AND 19.3 AND parallax BETWEEN 0.6 AND 4.5 AND bp_rp BETWEEN 0.7 AND 3.1 AND (ruwe BETWEEN 2 AND 6 OR (ruwe<1.2 AND MOD(random_index,20)=0))"
    get = lambda i: q(f"SELECT {COL} FROM gaiadr4.gaia_source WHERE source_id BETWEEN {pix[i]*size} AND {(pix[i]+1)*size-1} AND {where}", f"pix_{pix[i]}", cache)
    with ThreadPoolExecutor(4) as ex:
        A = [x for r in ex.map(get, range(int(ns))) for x in r]
    arr = lambda x: np.array([[v[k] for k in K[1:]] for v in x], float).reshape(-1, 6)
    A = arr(A); R = []
    for s in S:
        g, b, p = box(s); m = (abs(A[:, 0] - g) < .25) & (abs(A[:, 1] - b) < .15) & (abs(A[:, 2] / p - 1) < .25); z = s[K[5]]; r = {k: (None if v != v else v) for k, v in s.items()}
        for nm, X in (("calm", A[m & (A[:, 3] < 1.2)]), ("disturbed", A[m & (A[:, 3] >= 2)])):
            h = X[:, 4]; h = h[np.isfinite(h)]; f = X[:, 5]; f = f[np.isfinite(f)]; ok = len(h) > 0
            r[nm] = dict(n=len(X), n_with_value=len(h), median=float(np.median(h)) if ok else None, p16_p84=np.percentile(h, [16, 84]).tolist() if ok else None,
                         share_at_or_above_star=float(np.mean(h >= z)) if ok and z == z else None, share_at_or_below_star=float(np.mean(h <= z)) if ok and z == z else None,
                         multi_peak_median=float(np.median(f)) if len(f) else None, multi_peak_share_0_or_1=float(np.mean(f <= 1)) if len(f) else None)
        R.append(r); print(s["source_id"], round(g, 1), z, r["calm"], r["disturbed"])
    json.dump(R, open(outf, "w"), indent=1)


main(*sys.argv[1:])

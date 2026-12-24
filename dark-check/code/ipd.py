"""python3 ipd.py ids.txt out.json : ipd columns of the 17 stars against matched controls (ESA TAP, public, one star at a time)."""
import csv, io, json, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
U = "https://gea.esac.esa.int/tap-server/tap/sync"
COL = "source_id,phot_g_mean_mag,bp_rp,parallax,ruwe,ipd_gof_harmonic_amplitude,ipd_frac_multi_peak"


def q(s):
    for k in range(4):
        try:
            r = urllib.request.urlopen(U, urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=s)).encode(), timeout=100).read().decode()
            return [{a: (float(b) if a != "source_id" and b else (b or None)) for a, b in x.items()} for x in csv.DictReader(io.StringIO(r))]
        except Exception as e:
            print("retry", k, str(e)[:80], flush=True); time.sleep(10 * (k + 1))
    return None


def controls(s):
    g, c, p = s["phot_g_mean_mag"], s["bp_rp"], s["parallax"]; out = {}
    for nm, cut in (("calm", "ruwe<1.2"), ("disturbed", "ruwe BETWEEN 2 AND 6")):
        # random_index slice first, so that the database reads a random part of the sky
        got = []
        for a, b in ((0, 30), (30, 200), (200, 600)):
            if len(got) >= 500: break
            x = q(f"SELECT TOP 1000 {COL} FROM gaiadr4.gaia_source WHERE random_index BETWEEN {a*10**6} AND {b*10**6} AND phot_g_mean_mag BETWEEN {g-.25} AND {g+.25} "
                  f"AND bp_rp BETWEEN {c-.15} AND {c+.15} AND parallax BETWEEN {.75*p} AND {1.25*p} AND {cut}")
            if x is None: break
            got += x
        out[nm] = got
        print(s["source_id"], nm, len(got), flush=True)
    return s, out


def main(ids, outf):
    S = q(f"SELECT {COL} FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(open(ids).read().split())})"); R = []
    with ThreadPoolExecutor(3) as ex:
        for s, C in ex.map(controls, S):
            r = dict(s)
            for nm, x in C.items():
                h = np.array([v["ipd_gof_harmonic_amplitude"] for v in x if v["ipd_gof_harmonic_amplitude"] is not None], float)
                m = np.array([v["ipd_frac_multi_peak"] for v in x if v["ipd_frac_multi_peak"] is not None], float)
                z = s["ipd_gof_harmonic_amplitude"]
                r[nm] = dict(n=len(x), n_with_value=len(h), median=float(np.median(h)) if len(h) else None, p16_p84=np.percentile(h, [16, 84]).tolist() if len(h) else None,
                             share_at_or_above_star=float(np.mean(h >= z)) if len(h) and z is not None else None,
                             share_at_or_below_star=float(np.mean(h <= z)) if len(h) and z is not None else None,
                             multi_peak_median=float(np.median(m)) if len(m) else None, multi_peak_share_zero_or_one=float(np.mean(m <= 1)) if len(m) else None)
            R.append(r); json.dump(R, open(outf, "w"), indent=1)


main(*sys.argv[1:])

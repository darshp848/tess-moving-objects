"""Ephemerides from JPL Horizons: Gaia hourly, Sun and giant planets every 2 days (barycentric, equatorial, au, TDB),
and the OBMT to TCB table from Gaia's commanded scan law. usage: ephem.py DIR"""
import sys, os, numpy as np, requests, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
J2010 = 2455197.5
def vec(cmd, a, b, step):
    for k in range(6):
        r = "no answer"
        try:
            r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", timeout=120, params=dict(format="text", COMMAND=f"'{cmd}'", OBJ_DATA="NO",
                MAKE_EPHEM="YES", EPHEM_TYPE="VECTORS", CENTER="'@0'", START_TIME=f"'{a}'", STOP_TIME=f"'{b}'", STEP_SIZE=f"'{step}'", VEC_TABLE="2",
                REF_PLANE="FRAME", OUT_UNITS="AU-D", CSV_FORMAT="YES")).text
        except requests.RequestException as e: r = str(e)
        if "$$SOE" in r: return np.array([[float(l.split(",")[0])] + [float(x) for x in l.split(",")[2:8]] for l in r.split("$$SOE")[1].split("$$EOE")[0].strip().split("\n")])
        time.sleep(5)
    raise IOError(r[:500])
def main(D):
    if not os.path.exists(D + "/gaia_eph.npy"):
        R = [vec("-139479", *x, "1h") for x in [("2014-07-01", "2015-01-02")] + [(f"{y}-01-01", f"{y+1}-01-02") for y in range(2015, 2020)] + [("2020-01-01", "2020-02-15")]]
        a = np.concatenate(R); _, i = np.unique(a[:, 0], return_index=True); np.save(D + "/gaia_eph.npy", a[i])
    if not os.path.exists(D + "/planets.npy"):
        P = [vec(c, "2013-01-01", "2028-01-01", "2d") for c in ("10", "5", "6", "7", "8")]
        np.save(D + "/planets.npy", np.stack(P))           # body, time, (jd, x, y, z, vx, vy, vz)
    if not os.path.exists(D + "/obmt_tcb.npy"):
        from rangefile import RangeFile, get
        import pyarrow.parquet as pq
        B = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Auxiliary/CommandedScanLaw/"; o = []
        for l in get(B + "_data_file_sizes.txt").decode().split("\n"):
            if ".parquet" in l:
                p, s = l.split(); d = pq.ParquetFile(RangeFile(B + p[2:], int(s)), pre_buffer=True).read(columns=["jd_time", "obmt_time"])
                a = np.c_[d["obmt_time"].to_numpy().astype(float), d["jd_time"].to_numpy()]; a = a[np.argsort(a[:, 0])]; o += [a[::60], a[-1:]]
        o = np.concatenate(o); _, i = np.unique(o[:, 0], return_index=True); np.save(D + "/obmt_tcb.npy", o[i])
if __name__ == "__main__": main(sys.argv[1])

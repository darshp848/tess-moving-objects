"""Positions used in review R. All copied from the sources named; times are JD UTC."""
import numpy as np, re
from astropy.time import Time
# Worker C's DECam positions (origin/survey-c results/followup/s0003_374_1776_orbit.json): image, MJD mid UTC, RA, Dec, sigma arcsec
C = [('c4d_151227_023318', 57383.10501, 17.912608, -9.349292, .08), ('c4d_170918_084653', 58014.36641, 23.835792, -7.187553, .07),
     ('c4d_171030_045329', 58056.20433, 22.835894, -7.595677, .06), ('c4d_171030_045528', 58056.20571, 22.835884, -7.595683, .07),
     ('c4d_181019_042521', 58410.18479, 25.215138, -6.550192, .12), ('c4d_181130_040106', 58452.16795, 24.264752, -6.738673, .06),
     ('c4d_181130_040304', 58452.16932, 24.264724, -6.738670, .07)]
# Follow-up agent F's own measurements (origin/fable-followup results/followup/s0003_1_3_374_1776_orbit_F.json "points")
F = [('c4d_151227_023318', 57383.10501784259, 17.912604887028817, -9.349278447494683), ('c4d_171030_045329', 58056.20433083333, 22.83590009849529, -7.595674221463876),
     ('c4d_171030_045528', 58056.20571283333, 22.835881020917014, -7.595681689869167)]
def cerati():
    out = []
    for l in open('/home/user/macrogrants/skydex/findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part5_part1_catalog_objects.psv'):
        if l.startswith('2026 XB1|'): v = l.strip().split('|'); out.append((Time(v[4].rstrip('Z'), scale='utc').jd, float(v[5]), float(v[6]), float(v[7])))
    return sorted(out)
def mpc():
    import json; out = []
    for l in json.load(open('/home/user/work-r/s3/mpc_obs.json'))[0]['OBS80'].split('\n'):
        if len(l) < 80: continue
        y, m, d = l[15:19], l[20:22], l[23:32]; jd = Time(f'{y}-{m}-{int(float(d)):02d}', scale='utc').jd + float(d) % 1
        r = l[32:44]; q = l[44:56]; ra = 15 * (float(r[0:2]) + float(r[3:5]) / 60 + float(r[6:]) / 3600); sg = -1 if q[0] == '-' else 1
        dec = sg * (float(q[1:3]) + float(q[4:6]) / 60 + float(q[7:]) / 3600); out.append((jd, ra, dec, l[77:80]))
    return out

"""Session G: which MPC distant-object orbits (Distant.txt, two-body from their own epoch) lie near a place on a date, seen from Earth's centre?
near_known.py Distant.txt MJD RA DEC [RADIUS_DEG]   Prints the nearest ones with distance, rate and how good the orbit is. Short arcs can be off by degrees:
they are listed apart with their pole distance to the target orbit if --pole I NODE is given."""
import sys, math, numpy as np
sys.path.insert(0, '../code_F'); import nb
def unpack(p):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[p[0]] + int(p[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
    from astropy.time import Time; return Time(f'{c}-{f(p[3]):02d}-{f(p[4]):02d}', scale='tt').mjd
def load(fn):
    R = []
    for l in open(fn):
        try: R.append(dict(a=float(l[92:103]), e=float(l[70:79]), i=float(l[59:68]), node=float(l[48:57]), peri=float(l[37:46]), M=float(l[26:35]), ep=unpack(l[20:25]), U=l[105:106], nobs=l[117:122].strip(), arc=l[127:136].strip(), name=l[166:194].strip(), H=l[8:13].strip()))
        except (ValueError, KeyError): pass
    return R
def place(R, mjd):
    ob = nb.earth(mjd) - nb.body(10, mjd); out = []
    for r in R:
        if r['e'] >= 1 or r['a'] <= 0: out.append((np.nan, np.nan, np.nan)); continue
        n = math.degrees(math.sqrt(nb.K2 / r['a'] ** 3)); X, V = nb.from_elements(r['a'], r['e'], r['i'], r['node'], r['peri'], (r['M'] + n * (mjd - r['ep'])) % 360); d = X - ob; D = np.linalg.norm(d)
        n2 = (r['M'] + n * (mjd - D / nb.C - r['ep'])) % 360; X, V = nb.from_elements(r['a'], r['e'], r['i'], r['node'], r['peri'], n2); d = X - ob; D = np.linalg.norm(d); out.append((math.degrees(math.atan2(d[1], d[0])) % 360, math.degrees(math.asin(d[2] / D)), np.linalg.norm(X)))
    return np.array(out)
if __name__ == '__main__':
    R = load(sys.argv[1]); mjd, ra, de = map(float, sys.argv[2:5]); rad = float(sys.argv[5]) if len(sys.argv) > 5 and not sys.argv[5].startswith('-') else 3.
    P = place(R, mjd); P1 = place(R, mjd + 1); cd = math.cos(math.radians(de)); sep = np.hypot(((P[:, 0] - ra + 180) % 360 - 180) * cd, P[:, 1] - de); rate = np.hypot(((P1[:, 0] - P[:, 0] + 180) % 360 - 180) * cd, P1[:, 1] - P[:, 1]) * 3600 / 24
    print(len(R), 'orbits; within %.1f deg of RA %.4f Dec %.4f on MJD %.2f:' % (rad, ra, de, mjd))
    for j in np.argsort(sep):
        if not sep[j] < rad: break
        r = R[j]; print('  %.3f deg  %-28s r %.1f au rate %.2f "/h  a %.1f e %.2f i %.1f U %s nobs %s arc %s H %s' % (sep[j], r['name'], P[j, 2], rate[j], r['a'], r['e'], r['i'], r['U'], r['nobs'], r['arc'], r['H']))

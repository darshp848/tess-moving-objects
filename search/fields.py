"""python -m search.fields [first last]   ->  FIELDS_ALL.csv, one row per CCD-sector (Sectors 1-26 by default).

Columns
 n_ffic, date0, date1        calibrated frames in the MAST download list, first and last start time (UTC)
 ra, dec, ecl_lon, ecl_lat   CCD centre; min_abs_ecl_lat over a grid on the chip; gal_lat; elong = angle to the Sun at mid-sector
 star_dens_G15               Gaia DR3 stars with G < 15 per sq deg (3.4 sq deg cells averaged over the chip)
 retro_7 ... retro_22        speed (px/day) of a circular orbit at that many au, moving parallel to the ecliptic, at the CCD
                             centre at mid-sector, observer moving with the Earth-Moon barycentre (no TESS wobble)
 mb_2.2, mb_3.3, hilda_4.0, trojan_5.2   the same for asteroids. Empty: no such geometry
 mb_min, mb_max              slowest and fastest circular prograde main-belt orbit, 2.2-3.3 au, inclination up to 20 deg
 known_mb, known_hilda, known_trojan, known_far
                             catalogued objects on the chip at mid-sector that move 6-18 px/day (same smooth observer):
                             r < 3.6, 3.6-4.6, 4.6-5.6 with V < 20.5, and r > 5.6 au with V < 21.5
 s_lat, s_cover, s_depth, score, rank    a suggestion only, see score()
"""
import csv, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests
from astropy.coordinates import SkyCoord
import astropy.units as u
from .known import (CACHE, CLIGHT, GMS, MASS, OUT, body, eph, field, get, key_btjd, load_orbits, mids, sector_days, sky2pix,
                    sky2unit, states, sun_state, tess, vmag, wcs_of, EPS)
PIX = 21.0                                   # arcsec, replaced per CCD by the WCS scale
POLE = np.array([0, -np.sin(EPS), np.cos(EPS)])


def frames(sector):
    f = CACHE / f'ffic_{sector:04}.txt'
    if not f.exists():
        t = get(f'https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_ffic.sh', timeout=300).text
        f.write_text('\n'.join(re.findall(r'-o (\S+_ffic\.fits)', t)))
    d = {}
    for n in f.read_text().split('\n'):
        m = re.match(r'tess(\d{13})-s(\d{4})-(\d)-(\d)-', n); d.setdefault((int(m[3]), int(m[4])), set()).add(m[1])
    return {k: sorted(v) for k, v in d.items()}


def gaia():
    """Stars with G < 15 per HEALPix cell (order 5, nested, ICRS)."""
    f = CACHE / 'gaia_g15_hpx5.csv'
    if not f.exists():
        r = requests.post('https://gea.esac.esa.int/tap-server/tap/async', timeout=60, allow_redirects=False, data=dict(
            REQUEST='doQuery', LANG='ADQL', FORMAT='csv', PHASE='RUN',
            QUERY='SELECT GAIA_HEALPIX_INDEX(5, source_id) AS hpx, COUNT(*) AS n FROM gaiadr3.gaia_source WHERE phot_g_mean_mag<15 GROUP BY hpx'))
        j = r.headers['location']
        while (p := get(j + '/phase').text) not in ('COMPLETED', 'ERROR', 'ABORTED'): time.sleep(5)
        assert p == 'COMPLETED', p
        f.write_text(get(j + '/results/result').text)
    n = np.zeros(12288)
    for l in f.read_text().split()[1:]: a, b = l.split(','); n[int(float(a))] = int(b)
    return n / (41252.96 / 12288)


def earth(T):
    p, v = eph()[0, 3].compute_and_differentiate(T, 0.); s, sv = [z[0] for z in sun_state(T)]
    return p / 149597870.7 - s, v / 149597870.7 - sv           # heliocentric position and velocity


def rate(n, R, VR, r, inc=0., node=1, scale=PIX):
    """Sky speed (px/day) of a circular orbit of radius r seen in direction n. The orbit is parallel to the ecliptic there
    (its inclination is the latitude) or tilted by inc (rad) from that direction. Two crossings when r < |R|: farther one."""
    b = R @ n; q = b * b - R @ R + r * r
    if q < 0 or (D := -b + np.sqrt(q)) <= 0: return np.nan
    P = R + D * n; e = np.cross(POLE, P); e /= np.linalg.norm(e); k = np.cross(P / r, e)
    V = np.sqrt(GMS / r) * (np.cos(inc) * e + node * np.sin(inc) * k) - VR
    return float(np.linalg.norm(V - (V @ n) * n) / D * 206264.8 / scale)


def score(r):
    """Suggested ranking, not measured. Relative odds of an undiscovered Centaur above the detection limit.
    s_lat: latitude falloff of Centaurs, taken as exp(-|b| / 12 deg) + 0.05 (assumption).
    s_cover: 2 within 15 deg of the galactic plane, 1.5 at Dec > +30, 0.5 more if both, 1 elsewhere (assumption).
    s_depth: 10^(0.6 dm), dm = 0.625 log10(n_ffic / 1200) - 0.35 log10(star_dens / 150), dm at most 0 for the star term
             (assumption, to be replaced by the injection results)."""
    a, b = abs(r['gal_lat']) < 15, r['dec'] > 30
    r['s_lat'] = round(np.exp(-abs(r['ecl_lat']) / 12) + .05, 3); r['s_cover'] = 2.5 if a and b else 2. if a else 1.5 if b else 1.
    dm = .625 * np.log10(r['n_ffic'] / 1200) - max(0., .35 * np.log10(r['star_dens_G15'] / 150)); r['s_depth'] = round(10 ** (.6 * dm), 3)
    r['score'] = round(r['s_lat'] * r['s_cover'] * r['s_depth'], 4)


def main(first=1, last=26):
    from astropy_healpix import HEALPix
    hp = HEALPix(32, 'nested', frame='icrs'); dens = gaia(); sector_days(); rows = []; o = load_orbits(); t0 = time.time()
    fr = dict(zip(range(first, last + 1), ThreadPoolExecutor(3).map(frames, range(first, last + 1))))
    jobs = [(s, c, d) for s in fr for c in range(1, 5) for d in range(1, 5)]
    def head(j):
        try: return field(*j)
        except Exception as e: return e
    with ThreadPoolExecutor(2) as p:
        H = {}
        for n, (j, h) in enumerate(zip(jobs, p.map(head, jobs))):
            H[j] = h
            if n % 50 == 0: print(f'headers {n}/{len(jobs)}, {time.time()-t0:.0f} s', flush=True)
    g = np.linspace(0, 2047, 9); gx, gy = [a.ravel() for a in np.meshgrid(g, g)]
    for s in fr:
        T = mids()[s]; R, VR = earth(T); sun = sun_state(T)[0][0]; svel = sun_state(T)[1][0]
        S = np.asarray(states(s)); O = tess(s)(T - 2457000)
        P = S[:3].astype(float); D = P - O[:, None]; d = np.sqrt((D ** 2).sum(0)); r = np.sqrt(((P - sun[:, None]) ** 2).sum(0))
        m = vmag(o['H'], o['G'], o['kind'], r, d, np.linalg.norm(O - sun)); q = np.where(m < np.where(r > 5.6, 21.5, 20.5))[0]
        V = S[3:, q].astype(float); D, d, r = D[:, q] - V * d[q] / CLIGHT, d[q], r[q]; n = D / np.sqrt((D ** 2).sum(0))
        W = V - svel[:, None] - VR[:, None]; mu = np.sqrt(((W - (W * n).sum(0) * n) ** 2).sum(0)) / d * 206264.8
        ra, dec = np.rad2deg(np.arctan2(n[1], n[0])) % 360, np.rad2deg(np.arcsin(n[2]))
        for c in range(1, 5):
            for k in range(1, 5):
                h = H[s, c, k]
                if isinstance(h, Exception): print('no header', s, c, k, h); continue
                w = wcs_of(h); G = SkyCoord(*w.all_pix2world(gx, gy, 0), unit='deg'); C = SkyCoord(*w.all_pix2world(1023.5, 1023.5, 0), unit='deg')
                scale = SkyCoord(*w.all_pix2world(973.5, 1023.5, 0), unit='deg').separation(SkyCoord(*w.all_pix2world(1073.5, 1023.5, 0), unit='deg')).arcsec / 100
                nn = sky2unit(C.ra.deg, C.dec.deg); E = C.barycentrictrueecliptic if 0 else C.barycentricmeanecliptic
                f = fr[s][c, k]; z = lambda a: str(np.datetime64(f'{a[:4]}-01-01T00:00:00') + np.timedelta64((int(a[4:7]) - 1) * 86400 + int(a[7:9]) * 3600 + int(a[9:11]) * 60, 's'))[:16]
                e = dict(sector=s, cam=c, ccd=k, ra=round(C.ra.deg, 3), dec=round(C.dec.deg, 3), ecl_lon=round(E.lon.deg, 2), ecl_lat=round(E.lat.deg, 2),
                         min_abs_ecl_lat=round(float(np.abs(G.barycentricmeanecliptic.lat.deg).min()), 2), gal_lat=round(C.galactic.b.deg, 2),
                         elong=round(float(np.rad2deg(np.arccos(nn @ -R / np.linalg.norm(R)))), 1), n_ffic=len(f), date0=z(f[0]), date1=z(f[-1]),
                         star_dens_G15=int(dens[hp.skycoord_to_healpix(G)].mean()), scale=round(float(scale), 2))
                for lab, a in (('retro_7', 7), ('retro_10', 10), ('retro_15', 15), ('retro_22', 22), ('mb_2.2', 2.2), ('mb_3.3', 3.3), ('hilda_4.0', 4.), ('trojan_5.2', 5.2)):
                    x = rate(nn, R, VR, a, scale=scale); e[lab] = '' if np.isnan(x) else round(x, 2)
                # orbits with inclination <= 20 deg that pass this latitude
                L = [rate(nn, R, VR, a, i, sg, scale) for a in np.arange(2.2, 3.31, .1) for sg in (-1, 1) for i in local_tilt(nn, R, a)]
                L = [x for x in L if np.isfinite(x)]; e['mb_min'], e['mb_max'] = (round(min(L), 1), round(max(L), 1)) if L else ('', '')
                x, y = sky2pix(w, ra, dec); on = (x > -.5) & (x < 2047.5) & (y > -.5) & (y < 2047.5) & (mu / scale > 6) & (mu / scale < 18)
                for lab, a, b in (('known_mb', 0, 3.6), ('known_hilda', 3.6, 4.6), ('known_trojan', 4.6, 5.6), ('known_far', 5.6, 999)):
                    e[lab] = int((on & (r > a) & (r <= b)).sum())
                score(e); rows.append(e)
        print(f'sector {s} done, {time.time()-t0:.0f} s', flush=True)
    for i, e in enumerate(sorted(rows, key=lambda e: -e['score'])): e['rank'] = i + 1
    f = OUT.parent / 'FIELDS_ALL.csv'
    with open(f, 'w', newline='') as fh: W = csv.DictWriter(fh, rows[0].keys()); W.writeheader(); W.writerows(rows)
    print(len(rows), 'rows', f)


def local_tilt(n, R, a, imax=np.deg2rad(20)):
    """Angles between the motion and the ecliptic parallel for inclinations from the latitude up to imax: cos i = cos b cos t."""
    b = R @ n; q = b * b - R @ R + a * a
    if q < 0 or (D := -b + np.sqrt(q)) <= 0: return []
    lat = np.arcsin((R + D * n) @ POLE / a)
    if abs(lat) > imax: return []
    return np.linspace(0, np.arccos(min(1, np.cos(imax) / np.cos(lat))), 4)


if __name__ == '__main__': main(*map(int, sys.argv[1:]))

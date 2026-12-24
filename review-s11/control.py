"""Controls for step 1: known objects through the same code. usage: control.py s11|s37"""
import sys, json, numpy as np, requests, rev, step1
UA = {'User-Agent': 'research-script/1.0'}
def horizons_tess(des, t0, t1, step='1h', center="'500@-95'"):
    p = dict(format='text', COMMAND=f"'DES={des};'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER=center, START_TIME=f"'JD{2457000+t0}'", STOP_TIME=f"'JD{2457000+t1}'",
             STEP_SIZE=f"'{step}'", QUANTITIES="'1,9,19,20'", CSV_FORMAT='YES', ANG_FORMAT='DEG', CAL_FORMAT='JD', TIME_TYPE='TT' if False else 'UT', EXTRA_PREC='YES')
    r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=p, headers=UA, timeout=180); t = r.text
    if '$$SOE' not in t: raise RuntimeError(t[-1500:])
    rows = [l.split(',') for l in t[t.index('$$SOE') + 5:t.index('$$EOE')].strip().splitlines()]
    def f(v):
        try: return float(v)
        except: return np.nan
    # JD_UT, , , RA, DEC, APmag(or T-mag), S-brt(or N-mag), r, rdot, delta, deldot
    return np.array([[f(l[0]) - 2457000 + 69.184 / 86400, f(l[3]), f(l[4]), f(l[5]), f(l[7]), f(l[9])] for l in rows])
if __name__ == '__main__':
    which = sys.argv[1]
    if which == 's11': c = dict(sec=11, tag='s0011_1_4_ctl', des='2013 AZ60', tr=(1596.5, 1624.5))
    else: c = dict(sec=37, tag='s0037_1_2', des='2012 TM358', tr=(2306.5, 2334.0))
    eph = horizons_tess(c['des'], *c['tr'])
    meta = json.load(open(rev.D + c['tag'] + '_meta.json'))
    from astropy.wcs import WCS; from astropy.io import fits
    w = WCS(fits.Header.fromstring(meta['hdr'], sep='\n'))
    xy = w.all_world2pix(eph[:, 1:3], 0)
    inb = (xy[:, 1] > meta['y0'] + 12) & (xy[:, 1] < meta['y1'] - 12) & (xy[:, 0] > 60) & (xy[:, 0] < 2080)
    tin = eph[inb, 0]; print(c['des'], 'in band BTJD', tin.min(), tin.max(), 'V', np.nanmean(eph[inb, 3]), 'delta', np.nanmean(eph[inb, 5]), 'r', np.nanmean(eph[inb, 4]))
    if which == 's37':  # short arc of a main-belt asteroid: keep at most 8 days about the middle of its time in the band
        tm = (tin.min() + tin.max()) / 2; inb &= np.abs(eph[:, 0] - tm) < 4; tin = eph[inb, 0]
    tref = float(tin.mean()); dt = eph[inb, 0] - tref
    # start values: quadratic through the GEOCENTRIC ephemeris, so that the TESS parallax term is not counted twice
    eg = horizons_tess(c['des'], *c['tr'], center="'500@399'"); xyg = w.all_world2pix(eg[:, 1:3], 0)
    cx = np.polyfit(dt, xyg[inb, 0], 2); cy = np.polyfit(dt, xyg[inb, 1], 2)
    print('rms of quadratic about geocentric path px', np.std(xyg[inb, 0] - np.polyval(cx, dt)), np.std(xyg[inb, 1] - np.polyval(cy, dt)), 'TESS minus geocentric px rms', np.std(xy[inb, 0] - xyg[inb, 0]), np.std(xy[inb, 1] - xyg[inb, 1]))
    xlo = int(max(44, xy[inb, 0].min() - 300)); xhi = int(min(2092, xy[inb, 0].max() + 300))
    c.update(x=cx[2], y=cy[2], vx=cx[1], vy=cy[1], ax=2 * cx[0], ay=2 * cy[0], tref=tref, dist=float(np.nanmean(eph[inb, 5])), xlo=xlo, xhi=xhi)
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in c.items()})
    r = rev.load_raw(c['tag'], xlo, xhi)
    if which == 's37':
        k = (r['t'] > tin.min()) & (r['t'] < tin.max())
        r['t'] = r['t'][k]; r['cube'] = r['cube'][k]; r['stray'] = r['stray'][k]
    r = rev.clean(r)
    out, r, par, trk = step1.run(c, c['des'], r=r)
    out.update(V_jpl=float(np.nanmean(eph[inb, 3])), dist_jpl=c['dist'], start={k: c[k] for k in ('x', 'y', 'vx', 'vy', 'ax', 'ay', 'tref')})
    # offset of fitted track from the JPL ephemeris pixels
    ex = np.interp(r['t'], eph[:, 0], xy[:, 0]); ey = np.interp(r['t'], eph[:, 0], xy[:, 1])
    out['fit_minus_jpl_px'] = [float(np.nanmedian(trk[0] - ex)), float(np.nanmedian(trk[1] - ey)), float(np.nanstd(trk[0] - ex)), float(np.nanstd(trk[1] - ey))]
    print('fit minus JPL px', out['fit_minus_jpl_px'])
    json.dump(out, open(f'control_{which}.json', 'w'), indent=1)
    np.save(f'control_{which}_stack.npy', rev.shift_add(r, *trk))

"""Compact table of MPC isolated tracklets (unlinked detections), July 2018 to October 2021. Usage: itf_build.py DATADIR"""
import gzip, sys, numpy as np
from pathlib import Path
from astropy.time import Time
D = Path(sys.argv[1]); key = []; day = []; ra = []; dec = []; mag = []
jd = {}
with gzip.open(D/'mpc/itf.txt.gz', 'rt', encoding='latin1') as f:
    for l in f:
        ym = l[15:22]
        if not '1995 01' <= ym <= '2026 12' or l[14] in 'sRrvXx': continue
        try:
            k = l[15:25]
            if k not in jd: jd[k] = Time(k.replace(' ', '-').strip(), scale='utc').tt.jd
            t = jd[k]+float('0'+l[25:32].strip())
            r = 15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600)
            d = int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600
            d = -d if l[44] == '-' else d
        except ValueError: continue
        key.append(l[5:12]+l[77:80]+k); day.append(t); ra.append(r); dec.append(d)
        try: mag.append(float(l[65:70]))
        except ValueError: mag.append(np.nan)
key = np.array(key); day, ra, dec, mag = map(np.array, (day, ra, dec, mag))
o = np.lexsort((day, key)); key, day, ra, dec, mag = key[o], day[o], ra[o], dec[o], mag[o]
s = np.flatnonzero(np.r_[True, key[1:] != key[:-1]]); e = np.r_[s[1:], len(key)]-1
c = np.cos(np.radians(dec[s])); dt = day[e]-day[s]
with np.errstate(all='ignore'):
    x = ((ra[e]-ra[s]+180)%360-180)*c*3600/dt; y = (dec[e]-dec[s])*3600/dt
cs = np.r_[0, np.cumsum(np.nan_to_num(mag))]; nn = np.r_[0, np.cumsum(np.isfinite(mag))]
with np.errstate(all='ignore'): m = (cs[e+1]-cs[s])/(nn[e+1]-nn[s])
np.savez(D/'itf_all.npz', key=key[s], t=day[s], ra=ra[s], dec=dec[s], vx=x, vy=y, dt=dt, n=e-s+1, mag=m)
print('observations', len(key), 'tracklets', len(s))

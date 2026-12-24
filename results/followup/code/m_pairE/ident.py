"""JPL sb_ident around a place and time seen from W84 (DECam). args: RA Dec JD(UTC) halfwidth_deg vmax"""
import sys, json, requests, numpy as np
def ident(ra, dec, jd, hw=.3, vmax=23.):
    h = ra / 15; hm = lambda v: f'{int(v):02d}-{int(v % 1 * 60):02d}-{(v * 60 % 1) * 60:05.2f}'; s = 'M' if dec < 0 else ''
    from astropy.time import Time
    q = {'mpc-code': 'W84', 'obs-time': Time(jd, format='jd').strftime('%Y-%m-%d_%H:%M:%S'), 'fov-ra-center': hm(h), 'fov-dec-center': s + hm(abs(dec)), 'fov-ra-hwidth': f'{hw / np.cos(np.radians(dec)):.4f}', 'fov-dec-hwidth': f'{hw:.4f}', 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false', 'vmag-lim': str(vmax)}
    r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=170, headers={'User-Agent': 'python-requests'}); return r.status_code, r.json()
if __name__ == '__main__':
    a = list(map(float, sys.argv[1:])); c, j = ident(*a); print(c, {k: v for k, v in j.items() if not k.startswith('data') and k not in ('signature', 'elem')}); [print(x) for k in j if k.startswith('data') for x in j[k]]

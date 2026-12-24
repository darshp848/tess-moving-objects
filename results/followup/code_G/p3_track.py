"""p3_track.py : walk the five-night orbit every 3 days through the observing seasons 2014 to 2024, ask the Legacy viewer which DECam exposures hold each point,
keep those taken within 1.6 days of the point's date, then compute the exact predicted place at the exposure time. Adds them to pred5.json (new file pred5b.json). No pixels."""
import p3_env, pix, sys, json, re, time, requests, numpy as np
import p3_nbody_e as nb
from astropy.time import Time
from search import known
def mjd_of(im, exp=90.): d, s = pix.A.decam_sec(im); return Time('20%s-%s-%s' % (d[:2], d[2:4], d[4:6])).mjd + (s + exp / 2) / 86400
W = p3_env.W; A = pix.A; obs = json.load(open(W + 'obs5.json')); f = nb.nfit('p3', obs); S = requests.Session(); S.headers['User-Agent'] = 'python-requests'
def vlst(ra, de):
    o = {}
    for y in ('ls-dr11', 'ls-dr10'):
        try: r = S.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=y), timeout=(10, 40))
        except requests.RequestException: time.sleep(3); continue
        if r.status_code != 200: continue
        for c, b, i in re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml[^>]*>decam (\w+) .*?(c4d_\d{6}_\d{6})' % y, r.text): o.setdefault(i, (y, c, b))
        time.sleep(.25)
    return o
days = [m for m in np.arange(56750., 60650., 3.)]; P, _ = nb.where(f, days, n=5); keep = []
for m, (ra, de) in zip(days, P):
    jd = m + 2400000.5; s = known.sun_state(jd)[0][0] - known.eph()[0, 3].compute(jd) / known.AU   # Sun from the barycentre
    if known.sky2unit(float(ra[0]), float(de[0])) @ (s / np.linalg.norm(s)) > np.cos(np.radians(55)): continue   # within 55 deg of the Sun
    keep.append((m, float(ra[0]), float(de[0])))
print(len(keep), 'track points', flush=True); found = {}
for k, (m, ra, de) in enumerate(keep):
    for i, v in vlst(ra, de).items():
        if abs(mjd_of(i) - m) <= 1.6: found[i] = v
    if k % 50 == 49: print(k + 1, 'points done, exposures so far', len(found), flush=True)
E = sorted(found); Q, _ = nb.where(f, [mjd_of(i) for i in E]); out = {}
for i, (a, b) in zip(E, Q):
    c = np.cos(np.radians(b[0])); V = np.cov(np.array([(a - a[0]) * c, b - b[0]]) * 3600) + .04 * np.eye(2); ww = np.sqrt(np.linalg.eigvalsh(V)); out[i] = dict(mjd=mjd_of(i), filt=found[i][2], ra=float(a[0]), dec=float(b[0]), cov=V.tolist(), ax=[float(ww[1]), float(ww[0])], layer=found[i][0], ccd=found[i][1]); print(i, found[i][2], 'RA %.5f Dec %.5f 1 sigma %.2f x %.2f arcsec' % (a[0], b[0], ww[1], ww[0]), flush=True)
json.dump(out, open(W + 'pred5b.json', 'w'), indent=0)

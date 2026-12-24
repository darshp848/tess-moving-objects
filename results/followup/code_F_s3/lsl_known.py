"""Legacy viewer exposures that hold a known object (control). Lists only."""
import sys, json, re, time, numpy as np, requests
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O, hz
from concurrent.futures import ThreadPoolExecutor
des = sys.argv[1]; out = O.W / ('ls_list_' + des.replace(' ', '') + '.json')
mjd = np.arange(56500., 58520., 2.); P = hz.radec(des, mjd); jd, ob = O.obs_site(mjd, None)
su = O.sun(jd) - ob; u = np.c_[np.cos(np.radians(P[:, 1])) * np.cos(np.radians(P[:, 0])), np.cos(np.radians(P[:, 1])) * np.sin(np.radians(P[:, 0])), np.sin(np.radians(P[:, 1]))]; el = np.degrees(np.arccos((u * su).sum(1) / np.linalg.norm(su, axis=1)))
def one(a):
    m, r, d = a
    for k in range(5):
        try:
            t = requests.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=f'{r:.5f}', dec=f'{d:.5f}', layer='ls-dr10'), headers={'User-Agent': 'research-client/1.0'}, timeout=(10, 60))
            if t.status_code == 500: return []
            if t.ok:
                rows = re.findall(r'/viewer/ccd/ls-dr10/([\w-]+)\.xhtml[^>]*>(\w+) (\w+) (\d+) (\w+)</a>, ([\d.]+) sec.*?\(([^ ]+) \[(\d+)\]\).*?MJD ([\d.]+)\)', t.text, re.S)
                return [dict(ccd=q[0], cam=q[1], filt=q[2], expnum=int(q[3]), chip=q[4], exptime=float(q[5]), file=q[6].split('/')[-1], mjd=float(q[8]), layer='ls-dr10') for q in rows if abs(float(q[8]) - m) <= 1.2]
        except requests.RequestException: pass
        time.sleep(2 + 2 * k)
    return []
R = {}
with ThreadPoolExecutor(6) as p:
    for res in p.map(one, [(m, r, d) for m, (r, d), e in zip(mjd, P[:, :2], el) if e > 50]):
        for q in res: R[q['ccd']] = q
R = sorted(R.values(), key=lambda q: q['mjd']); json.dump(R, open(out, 'w'))
for q in R: print(q['ccd'], q['filt'], q['exptime'], q['file'][:17], q['mjd'])

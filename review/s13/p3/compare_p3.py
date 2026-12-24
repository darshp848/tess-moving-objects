"""p3: my positions and orbit against session G's (read only after my_positions.json and my_orbit_p3.json were written)."""
import sys, os, json, subprocess, numpy as np
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '..')
import orbit, fit_orbit as fo
def show(path): return subprocess.run(['git', '-C', HERE, 'show', 'origin/fable-followup-2:' + path], capture_output=True, text=True).stdout
G = json.loads(show('results/followup/s0013_1_3_1528_1959_obs.json')); F = json.loads(show('results/followup/s0013_1_3_1528_1959_fit5.json'))
M = [r for r in json.load(open(HERE + 'my_positions.json'))['images'] if r.get('found')]; out = dict(positions=[])
for g, m in zip(G, M):
    c = np.cos(np.radians(m['dec_deg'])); dra = (m['ra_deg'] - g[1]) * c * 3600; dde = (m['dec_deg'] - g[2]) * 3600; dt = (m['mid_mjd_utc'] - g[0]) * 86400
    out['positions'].append(dict(label=g[4], exposure=m['exposure'], mine_minus_G_ra_arcsec=float(dra), mine_minus_G_dec_arcsec=float(dde), mine_minus_G_time_s=float(dt), my_err=[m['err_ra_cosdec_arcsec'], m['err_dec_arcsec']], my_sn=m['sn']))
    print('%-18s %s dRA %+.3f dDec %+.3f arcsec dt %+.1f s  my err %.3f %.3f  my S/N %.1f' % (g[4], m['exposure'], dra, dde, dt, m['err_ra_cosdec_arcsec'], m['err_dec_arcsec'], m['sn']))
print('G fit5 keys:', list(F.keys()))
out['G_fit5_keys'] = list(F.keys())
json.dump(out, open(HERE + 'compare_p3.json', 'w'), indent=1)

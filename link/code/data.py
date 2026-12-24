"""All evidence for A14 and A11 in one place: single exposures (old notes), night sums (Mt Lemmon, ZTF), TESS places."""
import json, re, subprocess, sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import splits as S
S.STN['500'] = (0., 0., 0.)
ROOT = Path(__file__).resolve().parents[2]
def git(f): return subprocess.check_output(['git', '-C', str(ROOT), 'show', 'origin/' + f], text=True)
def singles(o):
    P = json.load(open(ROOT / f'link/work/{o}.json'))['positions']; return [(p['utc_mid'].rstrip('Z'), p['stn'], p['ra_deg'], p['dec_deg'], p['rms_ra'], p['rms_dec']) for p in P]
def new(o):
    f = ROOT / 'link/positions.json'
    if not f.exists(): return []
    return [(p['utc_mid'].rstrip('Z'), p['stn'], p['ra_deg'], p['dec_deg'], p['rms_ra'], p['rms_dec']) for p in json.load(open(f)).get(o, {}).get('positions', [])]
def lemmon(o):
    t = git('archive-hunt:results/followup/extra_mt_lemmon.md'); t = t[t.index(f'## {o} ('):]; t = t[:t.index('\n## ', 5)]; out = []
    for l in t.splitlines():
        m = re.match(r'\| (20\d\d-\d\d-\d\d) (\d\d:\d\d:\d\d) \| G96 \| ([\d.]+) \| ([+-][\d.]+) \| ([\d.]+) \|', l)
        if m: out.append((f'{m[1]}T{m[2]}', 'G96', float(m[3]), float(m[4]), float(m[5]), float(m[5])))
    return out
def ztf14(): return [(p['utc'].replace(' ', 'T'), 'I41', p['ra'], p['dec'], p['err_arcsec'], p['err_arcsec']) for p in json.loads(git('lead:results/followup/n1_orbit.json'))['places'] if p['site'] == 'ztf']
def obj(L): return S.Obj(*[list(c) for c in zip(*L)])

"""Round 3 for P4: old DECam images at places fixed beforehand. Rules: FOLLOW-RULES.md, entry on round 3.
    python survey-p/follow/round3.py places P4r3 LIST.json      writes follow/P4r3/places.json (no image is opened)
    python survey-p/follow/round3.py look P4r3                  only after places.json is on origin/survey-p"""
import sys, pickle, subprocess
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
import follow
WIDE = 1.3; LIM = 60.; GMAG = 22.6; MINSN = 6.
STAR = dict(g=.2, r=-.1, i=-.1, z=-.2)       # how much fainter (+) a slightly red object of G 22.6 reads when the stars of the image set the scale; from usual colours, a guess
def cloud(G, n=3000):
    P = json.load(open(out('P4')/ 'cloud.json')); C = tight_cloud(P, G, n); return P, C


def places(nm, lst, G, name='places.json'):
    P, C = cloud(G); rows = []
    for v in json.load(open(lst)):
        r, d, E, N = C.places([v['jd']], [v['archive']]); a, b, pa = ellipse(E[:, 0], N[:, 0]); dep = {'g': 23.9, 'r': 23.5, 'i': 23., 'z': 22.3}[v['filt']] + 1.25 * np.log10(v['exptime'] / 90)
        rows.append(dict(archive=v['archive'], layer=v['layer'], ccd=v['ccd'], image=v['image'], filt=v['filt'], exptime=v['exptime'], jd=v['jd'], utc=Time(v['jd'], format='jd').iso[:19], ra=round(float(r[0]), 6), dec=round(float(d[0]), 6), ellipse95_used=[round(WIDE * a, 1), round(WIDE * b, 1), round(pa)], ellipse95_formal=[round(float(a), 1), round(float(b), 1)], usual_depth=round(float(dep), 1), depth=round(float(dep), 1), needed_depth_G=round(GMAG + 2.5 * np.log10(MINSN / 5), 2), region_ok=bool(WIDE * a <= LIM), opened='no'))
    el = C.tess_form(22.5)['el']; dump(out(nm) / name, dict(written=time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()), note='Predicted places. No image of this list was opened before this file was written, except to read the time in its header.', orbit={q: np.percentile(el[q], [2.5, 50, 97.5]).round(4).tolist() for q in ('a', 'e', 'i', 'q', 'node', 'peri', 'r')}, fit=dict(p=C.fit['p'], chi2=C.fit['chi2']), ground=G, state_barycentric_icrf_au_auperday=core.tostate(C.fit['par'], C.fr.F, C.fr.o0).tolist(), epoch_jd_tdb=C.t0, places=rows))
    for q in rows: log(q['utc'], q['filt'], q['exptime'], q['ccd'], q['ra'], q['dec'], q['ellipse95_used'], q['region_ok'])


def pushed(nm, name='places.json'):
    subprocess.run(['git', 'fetch', '-q', 'origin', 'survey-p'], cwd=ROOT); a = subprocess.run(['git', 'show', f'origin/survey-p:survey-p/follow/{nm}/{name}'], cwd=ROOT, capture_output=True, text=True).stdout; return a.strip() != '' and json.loads(a) == json.load(open(out(nm) / name))


def look(nm, name='places.json', res='result.json'):
    if not pushed(nm, name): raise SystemExit('places are not on origin/survey-p yet: no image is opened')
    J = json.load(open(out(nm) / name)); P, C = cloud(J['ground']); rows = []; follow.HALF = 300.
    for v in J['places']:
        if not v['region_ok']: rows.append(dict(image=v['image'], note='region too long, not opened')); continue
        try: n = measure_night([v], C, 300.)
        except Exception as e: n = repr(e)[:150]
        if isinstance(n, str): rows.append(dict(image=v['image'], utc=v['utc'], filt=v['filt'], note=n)); log(rows[-1]); continue
        pickle.dump(n, open(fi.W / 'nights' / f"{nm}_{v['ccd'].replace(' ', '_')}.pkl", 'wb')); a, b, pa = v['ellipse95_used']; t = np.radians(pa); u = n['X'] * np.sin(t) + n['Y'] * np.cos(t); w = n['X'] * np.cos(t) - n['Y'] * np.sin(t); inside = lambda x, y: ((x * np.sin(t) + y * np.cos(t)) / (a + .5)) ** 2 + ((x * np.cos(t) - y * np.sin(t)) / (b + .5)) ** 2 <= 1
        m = inside(n['X'], n['Y']); g = np.isfinite(n['z']); ar = n['step'] ** 2; ok = lambda c: abs(c['G'] - GMAG) < 1.; H = [c for c in n['cands'] if inside(c['E'], c['N']) and ok(c)]; O = [c for c in n['cands'] if not inside(c['E'], c['N']) and ok(c)]; lam = (len(O) + 1) / ((g & ~m).sum() * ar) * (g & m).sum() * ar; ex = 5 * 10 ** (.4 * (n['depth5'] - GMAG - STAR[v['filt']]))
        q = dict(image=v['image'], utc=v['utc'], filt=v['filt'], fwhm=n['fwhm'], depth5_G=n['depth5'], expected_sn=round(float(ex), 1), counts=bool(ex >= MINSN and np.isfinite(n['z'][m]).mean() >= .5), region=v['ellipse95_used'], region_usable=round(float(np.isfinite(n['z'][m]).mean()), 2), other_images=n['others'], spots_per_region_by_chance=round(float(lam), 4), highest_sn_in_region=round(float(np.nanmax(n['z'][m])), 1) if (g & m).any() else None, hits=[{k: c[k] for k in ('sn', 'G', 'E', 'N', 'ref_sn', 'sig')} | {k: place_of(n, c)[k] for k in ('ra', 'dec', 'jd')} for c in H]); rows.append(q); log(q)
    dump(out(nm) / res, dict(when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), images=rows)); return rows


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'places': places(a[2], a[3], json.load(open(out('P4r2') / 'chain.json'))['ground'])
    if a[1] == 'look': look(a[2])
    if a[1] == 'look_b': look(a[2], 'places_b.json', 'result_b.json')

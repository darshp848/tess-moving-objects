"""Collects lists and results into open/lemmon.json."""
import os, json, glob; S = os.environ['S'] + '/g96/'; R = os.environ['R']; out = {}
for f in sorted(glob.glob(S + 'lists/*.json')):
    q = json.load(open(f)); no = q['no']; o = dict(V=q['V'] and round(q['V'], 2), sector=q['sector'], mid_sector_mjd=round(q['mjd0'], 2), asked=q['asked'], images=len(q['images']), nights={k: {a: v[a] for a in ('n', 'frac', 'dt', 'half99')} for k, v in q['nights'].items()})
    if os.path.exists(f'{S}cut/{no}/nights.json'):
        N = json.load(open(f'{S}cut/{no}/nights.json')); o['prepared'] = {k: dict(dt=v.get('dt'), skip=v.get('skip'), refs=v.get('nref'), depth5=[i['m5'] for i in v.get('images', [])], fwhm=[i['fwhm'] for i in v.get('images', [])], names=[i['name'] for i in v.get('images', [])]) for k, v in N.items()}
    for g in sorted(glob.glob(f'{S}res/{no}_*.json')): r = json.load(open(g)); r.pop('true_from_middle', None); o.setdefault('sums', {})[os.path.basename(g)[len(no) + 1:-5]] = r
    out[no] = o
json.dump(dict(about='Mt Lemmon G96 images (Catalina Sky Survey, NASA PDS small-bodies node) summed along the orbit cloud of one-sector TESS signals. AI work, no astronomer has checked it. Nights: n images, frac = share of the cloud on the field, dt = days from mid-sector, half99 = half size of the cloud in arcsec.', objects=out), open(R + '/lemmon.json', 'w'), indent=0)

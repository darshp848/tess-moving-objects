"""Step 1b: images within 32 days that step 1 did not use, single-image limit S/N 5. Also the first 90 with that limit."""
import sys, time, re; from e7 import *
src = open(W + 'lib/search/followup.py').read(); a = 'm = np.abs(s) > 8 * n; psi.append'; assert src.count(a) == 1; exec(compile(src[src.index('def ztf_stack('):src.index('# ------------------------------------------------------------------ all ZTF')].replace(a, a.replace('8', '5')), 'z5', 'exec'), f.__dict__)
for nm in sys.argv[1:]:
    o = Path(W + 'run/' + nm); h, S = pickle.load(open(o / 'orbit.pkl', 'rb')); L = sorted(json.load(open(o / 'list.json'))['images'], key=lambda r: -r['maglim']); D = f.Cloud(S, 8000, -60, 60, seed=3, h=2.); r = json.load(open(o / 'ztf1b.json')) if (o / 'ztf1b.json').exists() else {}
    for k, v in (('rest', L[90:180]), ('first90', L[:90])):
        if k in r: continue
        r[k] = q = f.ztf_stack(D, sorted(v, key=lambda x: x['mjd']), inject=(21.3, 21.6, 21.9, 22.2, 22.5)); q['when'] = time.ctime(); q['maglim'] = [v[0]['maglim'], v[-1]['maglim']]; print(nm, k, json.dumps(q)[:1500], flush=True); (o / 'ztf1b.json').write_text(json.dumps(r, indent=1))

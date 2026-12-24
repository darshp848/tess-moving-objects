import sys; from e7 import *
old = f.legacy_at; f.legacy_at = lambda ra, de, layer="ls-dr10": [] if "north" in layer else old(ra, de, layer)      # the dr9-north list answers HTTP 500
for nm in sys.argv[1:]:
    o = Path(W + 'run/' + nm); h, S = pickle.load(open(o / 'stage_4.pkl', 'rb')); C = f.Cloud(S, 300, -1800, 2500, h=8.); L, bad, days = f.legacy_list(C, step=12., span=1700); print(nm, 'exposures', [(r['image'], round(r['day'])) for r in L], 'no answer', bad, 'days', days, flush=True); (o / 'legacy.json').write_text(json.dumps(L))
    if L: (o / 'dig.json').write_text(json.dumps(f.dig(C, L, o / 'ccd'), default=float, indent=1))

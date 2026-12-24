"""Own flux with all frames. usage: ownall.py NAME (band NAMEx_CCD must be there)"""
from common import *; import g12
n = sys.argv[1]; P = Path_(n); B = g12.band(n + 'x', P.ccd); r = g12.own_flux(n, P, 1., B); r.update(name=n, F_json=P.h['vet']['flux']); (HERE / f'ownall_{n}.json').write_text(json.dumps(r, indent=1)); print(json.dumps(r))

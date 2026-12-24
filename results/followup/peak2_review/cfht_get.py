import json, numpy as np, net, os
K = json.load(open('cadc_keep.json')); want = ['1038243', '1038244', '1038246', '1038247', '1038341', '1038342', '1038343', '1118978', '1118979', '1119092', '1119093', '1119094', '1119102', '1119103', '1119104']
os.makedirs('dl_cfht', exist_ok=True); seen = set()
for x in K:
    if x['obs_id'] not in want or x['obs_id'] in seen: continue
    seen.add(x['obs_id']); fn = f"dl_cfht/{x['obs_id']}p.fits"
    if os.path.exists(fn): continue
    code, b = net.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync', dict(ID=f"cadc:CFHT/{x['obs_id']}p.fits.fz", CIRCLE=f"{x['pra']:.5f} {x['pdec']:.5f} 0.05"), timeout=240, tries=2)
    print(x['obs_id'], code, len(b), b[:80] if code != 200 else '', flush=True)
    if code == 200 and b[:6] == b'SIMPLE': open(fn, 'wb').write(b)

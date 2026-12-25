"""Cut-outs of MegaCam images around predicted places (CADC caom2ops). cfht_get.py PRED.json DIR RADIUS_deg OBS ..."""
import sys, os, json, time, requests
P = {e['obs']: e for e in json.load(open(sys.argv[1]))}; D = sys.argv[2]; os.makedirs(D, exist_ok=True)
for k in sys.argv[4:]:
    e = P[k]
    for t in range(3):
        try: r = requests.get(f"https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{k}p.fits.fz&CIRCLE={e['ra']:.5f}%20{e['dec']:.5f}%20{sys.argv[3]}", headers={'User-Agent': 'astro-research-client/1.0'}, timeout=(10, 170))
        except requests.RequestException as x: print(k, type(x).__name__); time.sleep(5); continue
        if r.ok and r.content[:6] == b'SIMPLE': open(f'{D}/{k}.fits', 'wb').write(r.content); print(k, len(r.content)); break
        print(k, r.status_code, r.text.strip()[:90])
        if r.status_code == 400: break
        time.sleep(5)

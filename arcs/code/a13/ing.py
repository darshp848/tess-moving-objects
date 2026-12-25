"""Isaac Newton Group archive (CASU): exposures near the path of A13, year by year, with the distance of the pointing from the predicted place at that night."""
import csv, json, re, time, urllib.parse, urllib.request, numpy as np; from astropy.time import Time; from astropy.coordinates import SkyCoord
P = list(csv.DictReader(open('/home/user/tess-moving-objects/arcs/work/A13_path.csv'))); T = Time([p['utc'] for p in P]).mjd; ra = np.array([float(p['ra']) for p in P]); de = np.array([float(p['dec']) for p in P]); out = []; seen = set(); n = 0
for y in range(2000, 2027):
    k = [i for i, p in enumerate(P) if p['utc'][:4] == str(y)]
    for tel in ('INT', 'WHT'):
        q = urllib.parse.urlencode(dict(objname='', coordinates=SkyCoord(ra[k].mean(), (de[k].min()+de[k].max())/2, unit='deg').to_string('hmsdms', sep=':', precision=0), radius='180', nightobs='', telescope=tel, instrument='', waveband='', pattref='', runno='')).encode()
        try: t = urllib.request.urlopen(urllib.request.Request('http://casu.ast.cam.ac.uk/casuadc/ingarch/displayResults', data=q, headers={'User-Agent': 'python-client'}), timeout=80).read().decode('utf8', 'replace')
        except Exception as e: print(y, tel, 'ERROR', repr(e)[:100], flush=True); continue
        m = re.search(r'returned (\d+)', t); R = [[re.sub(r'<[^>]*>|&nbsp;', ' ', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S)]; R = [r for r in R if len(r) > 6]
        if y == 2000 and R: print(R[0])
        print(y, tel, m and m.group(1), len(R), flush=True); n += 1
        for r in R:
            j = ' '.join(r); d = re.search(r'\b(20\d\d)-?(\d\d)-?(\d\d)\b', j); c = re.search(r'(\d\d)[: ](\d\d)[: ]([\d.]+)\s*([+-]\d\d)[: ](\d\d)[: ]([\d.]+)', j)
            if not d or not c or j in seen: continue
            seen.add(j); t0 = Time('-'.join(d.groups())).mjd; h = SkyCoord(*[f'{a[0]}h{a[1]}m{a[2]}s' if i == 0 else f'{a[0]}d{a[1]}m{a[2]}s' for i, a in enumerate((c.groups()[:3], c.groups()[3:]))]); a, b = np.interp(t0+.5, T, ra), np.interp(t0+.5, T, de); s = np.hypot((h.ra.deg-a)*np.cos(np.radians(b)), h.dec.deg-b)
            if s < .6: out.append(dict(row=r, tel=tel, sep=round(float(s), 3))); print('   ', tel, round(float(s), 3), r, flush=True)
        time.sleep(1)
json.dump(out, open('/tmp/w/a13/ing.json', 'w'), indent=0); print('queries', n, 'rows seen', len(seen), 'near', len(out))

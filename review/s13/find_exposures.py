"""List Legacy Surveys viewer exposures at each rounded place; keep the rows whose archive file name matches the named image."""
import re, json, time, requests
UA = {'User-Agent': 'astro-research-client/1.0'}
IM = {'p1': [('c4d_180713_035806','g',290.0111,-38.8294),('c4d_180713_041303','r',290.0111,-38.8294),('c4d_190606_084903','g',293.8161,-38.5939),
             ('c4d_190808_010736','i',292.0856,-38.9039),('c4d_191005_015224','i',291.3033,-38.6600),('c4d_221009_024630','z',299.4028,-38.4072)],
      'p2': [('c4d_190517_073453','z',293.5044,-38.9450),('c4d_190606_084903','g',293.1033,-39.1300),('c4d_190623_085732','z',292.6233,-39.2617),
             ('c4d_190820_033640','z',290.8206,-39.3661),('c4d_191005_013804','i',290.2956,-39.0428),('c4d_210921_023423','z',296.3078,-38.3311),
             ('c4d_221009_024232','z',299.1206,-37.6594),('c4d_240627_082800','z',307.1178,-36.3711)]}
def get(url, params=None, timeout=90):
    for k in range(4):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200: return r
        except Exception as e: pass
        time.sleep(3 * (k + 1))
    return None
def listing(ra, de, layer):
    g = get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer))
    if g is None: return None
    rows = re.findall(r'/viewer/ccd/' + layer + r'/decam-(\d+)-(\w+)\.xhtml[^>]*>decam (\w) [^<]*</a>,\s*([\d.]+) sec \(x,y ~ (\d+),(\d+)\).*?(c4d_\d{6}_\d{6})', g.text, re.S)
    return sorted(set(rows))
if __name__ == '__main__':
    out = {}
    for o, L in IM.items():
        for n, f, ra, de in L:
            for layer in ('ls-dr10', 'ls-dr11'):
                rows = listing(ra, de, layer)
                if rows is None: print(o, n, layer, 'no answer'); continue
                me = [q for q in rows if q[6] == n]
                near = [q for q in rows if q[6][:10] == n[:10] and q[6] != n]
                print(o, n, f, layer, 'listed', len(rows), 'match:', me, 'same night:', near[:4], flush=True)
                out[f'{o}|{n}|{layer}'] = dict(place=[ra, de], rows=rows, match=me)
    json.dump(out, open('/home/user/work-r/s13/listing.json', 'w'), indent=0)

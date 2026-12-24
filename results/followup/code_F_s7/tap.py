"""NOIRLab Data Lab TAP, read-only, anonymous. q(adql) -> list of dicts."""
import csv, io, time, requests
UA = {'User-Agent': 'python-requests'}
def q(s, tries=8, maxrec=300000):
    e = ''
    for i in range(tries):
        try:
            r = requests.get('https://datalab.noirlab.edu/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s, MAXREC=maxrec), timeout=(15, 240), headers=UA)
            if r.ok and not r.text.lstrip().startswith('<'): return list(csv.DictReader(io.StringIO(r.text)))
            e = r.text[:3000]; e = e[e.find('ERROR'):][:300]
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(4 + 3 * i)
    raise RuntimeError(e)

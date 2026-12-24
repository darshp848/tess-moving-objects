import requests, csv, io, time
def q(sql, t=110, tries=2):
    for k in range(tries):
        try:
            r = requests.get('https://datalab.noirlab.edu/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql), timeout=(15, t))
            if r.ok and '<VOTABLE' not in r.text[:300]: return list(csv.DictReader(io.StringIO(r.text)))
            e = r.text[:600]
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(3)
    raise IOError(e)

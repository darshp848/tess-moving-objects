"""Downloads: Gaia DR3, Pan-STARRS stack cutouts at every place, other-night warps, Mt Lemmon cutouts, CFHT cutouts. get.py WORKDIR STEP"""
import sys, os, json, time, requests, csv, io, re; from concurrent.futures import ThreadPoolExecutor as TP
W = sys.argv[1] + '/'; UA = {'User-Agent': 'python-astro-client/1.0'}; pr = {}
for v in json.load(open('second/predicted.json')).values(): pr.update(v['places'])
IM = json.load(open('second/images.json')); BAND = lambda g: re.search(r'wrp\.(\w)\.', g['id']).group(1) if 'wrp' in g['id'] else 'r'
def get(u, f=None, post=None, n=3, t=90, **p):
    if f and os.path.exists(f) and os.path.getsize(f): return open(f, 'rb').read()
    e = None
    for k in range(n):
        try:
            r = requests.post(u, data=post, headers=UA, timeout=(15, t)) if post else requests.get(u, params=p, headers=UA, timeout=(15, t))
            if r.status_code == 200:
                if f: open(f, 'wb').write(r.content)
                return r.content
            e = r.status_code
            if e == 404: break
        except Exception as x: e = repr(x)[:120]
        time.sleep(3 + 7 * k)
    print('FAILED', (f or u)[-90:], e, flush=True); return None
def gaia(g):
    p = pr[g['id']]; q = f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({p['ra']:.4f},{p['dec']:.4f},{.3}))"
    get('https://gea.esac.esa.int/tap-server/tap/sync', W + f"cat/gaia_{g['id']}.csv", dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q, MAXREC=100000))
def stack(g):
    p = pr[g['id']]; r = get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', W + f"cat/fn_{g['id']}.csv", ra='%.6f' % p['ra'], dec='%.6f' % p['dec'], filters='griz', type='stack,warp', sep='comma')
    if not r: return
    L = list(csv.DictReader(io.StringIO(r.decode()))); C = [q for q in L if q['type'] == 'stack' and q['filter'] in 'gri']; b = BAND(g); me = g['id'].split('.')[-1]; N = {}
    if 'wrp' in g['id']:
        for q in L:
            if q['type'] == 'warp' and q['filter'] == b and abs(float(q['mjd']) - float(me.replace('_', '.'))) > .5: N.setdefault(int(float(q['mjd'])), []).append(q)
        C += [v[0] for k, v in sorted(N.items())[:5]]
    for q in C: get('https://ps1images.stsci.edu/cgi-bin/fitscut.cgi', W + f"ref/{g['id']}__{q['type']}_{q['filter']}_{q['mjd']}.fits", ra='%.6f' % p['ra'], dec='%.6f' % p['dec'], size=960, format='fits', red=q['filename'])
def css(g):
    p = pr[g['id']]; D = json.load(open(W + f"css_{g['object']}.json"))['data']
    for v in D:
        n = v['product_id'].split(':')[-1]
        if not n.startswith('g96'): continue
        get(v['cutout_url'].split('?')[0], W + f"css/{g['object']}_{n}.fits", ra='%.5f' % p['ra'], dec='%.5f' % p['dec'], size='24arcmin', format='fits')
def cfht(a):
    n, g, tag = a; p = pr[g['id']]; get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync', W + (f"img/{n}.fits" if not tag else f"ref/{g['id']}__cfht_{n}.fits"), n=2, t=100, ID=f'cadc:CFHT/{n}.fits.fz', CIRCLE='%.5f %.5f %s' % (p['ra'], p['dec'], 0.04 if not tag else 0.02))
for d in ('cat', 'ref', 'css', 'img'): os.makedirs(W + d, exist_ok=True)
G = {g['id']: g for g in IM}; T17 = ['2164376p', '2165468p', '2165469p', '2170829p', '2229696p']; s = sys.argv[2]
if s == 'gaia': f, J = gaia, IM
if s == 'stack': f, J = stack, IM
if s == 'css': f, J = css, [g for g in IM if g['stn'] == 'G96']
if s == 'cfht': f, J = cfht, [(n, G[n], 0) for n in ('2170829p',)] + [(b, G[a], 1) for a in T17[:3] for b in T17[:4] if G[a]['utc_mid'][:10] != G[b]['utc_mid'][:10]]
with TP(4) as x: list(x.map(f, J))
print(s, 'done')

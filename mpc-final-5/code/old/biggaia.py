"""One larger Gaia DR3 table per field serves all chips; import before tie is used."""
import os, io, time, requests, numpy as np, tie
S = os.environ['S']
def table(ra, de, r=.45):
    f = f'{S}/gaia/big_{ra:.1f}_{de:.1f}.npy'
    if os.path.exists(f): return np.load(f)
    q = f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{de:.5f},{r})) AND phot_g_mean_mag BETWEEN 15 AND 20.8 AND pmra IS NOT NULL"; q2 = q.replace('gaiadr3.gaia_source', '"I/355/gaiadr3"').replace('phot_g_mean_mag', 'Gmag').replace('pmra', 'pmRA').replace('pmdec', 'pmDE').replace("ra,dec,pmRA", 'RA_ICRS,DE_ICRS,pmRA').replace("'ICRS',ra,dec", "'ICRS',RA_ICRS,DE_ICRS")
    for k in range(8):
        try:
            u, s = (('https://gea.esac.esa.int/tap-server/tap/sync', q), ('https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync', q2))[k % 2]; t = requests.post(u, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=90).text; G = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1)
            if G.ndim == 2 and G.shape[1] == 5 and len(G) > 50: np.save(f, G); return G
            print('gaia', k, t[:1500].replace(chr(10),' ')[-900:])
        except Exception as x: print('gaia', k, repr(x)[:80])
        time.sleep(2 + 2 * k)
    raise RuntimeError('gaia')
FIELDS = [(328.7, -8.5), (329.3, -7.6)]
def gaia(ra, de, r=.2):
    c = min(FIELDS, key=lambda c: np.hypot(c[0] - ra, c[1] - de)); G = table(*c); return G[np.hypot((G[:, 0] - ra) * np.cos(np.radians(de)), G[:, 1] - de) < r]
tie.gaia = gaia

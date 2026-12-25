"""prep.py with Gaia DR3 taken from the Data Lab TAP service (the ESA service stopped answering at 00:36 UTC). Same columns. usage as prep.py"""
import sys, os, runpy, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import prep
W = prep.W
def gaia_dl(n, ra, dec, r=.24):
    f = W+f'cat/gaia_{n}.csv'
    if os.path.exists(f): return
    d = r/np.cos(np.radians(dec))
    b = prep.get('https://datalab.noirlab.edu/tap/sync', post=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaia_dr3.gaia_source WHERE ra between {ra-d:.4f} and {ra+d:.4f} and dec between {dec-r:.4f} and {dec+r:.4f}"))
    if isinstance(b, bytes) and b[:9] == b'source_id': open(f, 'wb').write(b.replace(b'NaN', b'')); print('gaia data lab', n, b.count(b'\n'), flush=True)
    else: print('gaia data lab failed', n, b[:100], flush=True)
c0 = prep.cats
def cats(n, ra, dec, r=.24): gaia_dl(n, ra, dec, r); c0(n, ra, dec, r)
prep.cats = cats
if __name__ == '__main__':
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prep.py')).read(); g = dict(prep.__dict__); g['__name__'] = '__main__'; i = src.index("if __name__ == '__main__'"); exec(compile(src[i:], 'prep_main', 'exec'), g)

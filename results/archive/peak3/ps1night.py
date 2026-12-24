import glob, sys, numpy as np, json, pickle, night, os
from astropy.io import fits; from astropy.wcs import WCS
P = '/tmp/claude-0/s/710951617327/scratchpad/p3/'
def load(n):
    I = []
    for e in E:
        if e['night'] != n: continue
        f = P + 'ps1w/' + e['image'].replace('.fits', '.cut.fits'); a, h = fits.getdata(f, header=True); m = fits.getdata(f.replace('.cut.fits', '.mask.cut.fits')); a = a.astype(float); bad = ~np.isfinite(a) | ((m & 0x3F7F) > 0) & ~((m & 0x3F7F) == 0x40)       # everything but SUSPECT (0x80), CONV.POOR (0x4000), LOW (0x40)
        x, y = map(int, WCS(h).all_world2pix(e['ra'], e['dec'], 0)); b = bad[y - 8:y + 9, x - 8:x + 9]
        if b.mean() > .5: continue
        a = np.where(bad, np.nanmedian(a), a); I.append(dict(a=a, bad=bad, w=WCS(h), jd=e['jd_mid'], site='F51', filt=e['filter'], name=e['image'].replace('rings.v3.skycell.', '').replace('.fits', ''), fwhm=h.get('CHIP.SEEING', 5.) if np.isfinite(h.get('CHIP.SEEING', 5.)) else 5., gmin=16.))
    return I
E = [e for e in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/places.json')) if e['camera'] == 'PS1']
if __name__ == '__main__':
    R = []
    for n in (sys.argv[1:] or sorted({e['night'] for e in E})):
        I = load(n)
        if not I: R.append(dict(night=n + ' PS1', n_used=0, result='all images masked at the place')); print(n, 'masked'); continue
        try: o, st, k = night.run(n + ' PS1', I, .25); pickle.dump((st, o), open(P + f'st_ps1_{n}.pkl', 'wb'))
        except Exception as x: o = dict(night=n + ' PS1', result='error ' + repr(x)); print(o)
        R.append(o); json.dump(R, open(P + 'r_ps1.json', 'w'))

"""Rule 3: the same sky place in single DECam images of other nights (Legacy Surveys viewer, DR10) and in the DR10 coadd."""
import sys, json, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import night, hunt, ls1
from concurrent.futures import ThreadPoolExecutor
def check(ra, de, jd, mag, layer='ls-dr10', nmax=14):
    """mag: dict filter -> brightness of the source. Highest S/N within 0.6" in each other-night image; expected S/N if it stood still."""
    L = sorted(set(l[:4] + l[6:] for l in ls1.listing(ra, de, layer) if l[2] in mag and abs(l[6] + 2400000.5 - jd) > .6), key=lambda l: -l[3]); by = {}
    for l in L: by.setdefault((l[2], int(l[4])), l)
    L = list(by.values())[:nmax]
    def one(l):
        try:
            I = hunt.Im(l[0], ra, de, l[2], 300, layer); return dict(image=l[1], filt=l[2], sn=round(I.at(ra, de), 2), expected=round(5 * 10 ** (.4 * (I.m5 - mag[l[2]])), 1), m5=round(float(I.m5), 2))
        except Exception as e: return dict(image=l[1], filt=l[2], err=repr(e)[:60])
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, L))
    return R
def tractor(ra, de, r=3.):
    c = np.cos(np.radians(de)); t = ls1.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.json', dict(ralo=ra - r / 3600 / c, rahi=ra + r / 3600 / c, declo=de - r / 3600, dechi=de + r / 3600)).json(); return t
if __name__ == '__main__':
    ra, de, jd = map(float, sys.argv[1:4]); mag = dict(g=23.3, r=22.4, i=21.9, z=21.5); mag = {k: mag[k] for k in (sys.argv[4] if len(sys.argv) > 4 else 'grz')}; R = check(ra, de, jd, mag)
    for x in R: print(x)
    try: t = tractor(ra, de); print('tractor within 3"', [(round(float(np.hypot((a[0] - ra) * np.cos(np.radians(de)), a[1] - de) * 3600), 2), b) for a, b in zip(t.get('rd', []), t.get('fluxes', [None] * 99))])
    except Exception as e: print('tractor', repr(e)[:100])

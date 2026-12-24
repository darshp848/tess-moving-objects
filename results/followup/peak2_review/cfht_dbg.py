import numpy as np
exec(open('cfht_diff.py').read().split("res = {}")[0].replace("for o, b in B.items(): b['fw'] = fwhm(b); log(o, b['filt'], 'second-moment FWHM arcsec', round(b['fw'], 2))", ""))
c = len(g) // 2
for o in ['1119092', '1119093', '1119094']:
    b = B[o]; a = samp(b, E, N)
    for p in ['1118978', '1118979']:
        t = samp(B[p], E, N, ref=b); dE, dN = cfht.tan(b['ra'], b['de'], B[p]['ra'], B[p]['de'])
        x = B[p]['A'][0][0] * dE + B[p]['A'][0][1] * dN + B[p]['A'][0][2]; y = B[p]['A'][1][0] * dE + B[p]['A'][1][1] * dN + B[p]['A'][1][2]
        print(o, p, 'offset arcsec', round(float(dE), 1), round(float(dN), 1), 'pixel in template', round(float(x), 1), round(float(y), 1), 'of', B[p]['d'].shape[::-1], '| a: median', round(float(np.nanmedian(a)), 3), 'mad', round(float(1.4826 * np.nanmedian(np.abs(a - np.nanmedian(a)))), 3), 'max', round(float(np.nanmax(a)), 2), '| t: median', round(float(np.nanmedian(t)), 3), 'mad', round(float(1.4826 * np.nanmedian(np.abs(t - np.nanmedian(t)))), 3), 'min', round(float(np.nanmin(t)), 2), 'max', round(float(np.nanmax(t)), 2))
def show2(m, e0, n0, title):
    print(title); k = 7
    j0 = np.argmin(np.abs(g - n0)); i0 = np.argmin(np.abs(g - e0))
    for jj in range(j0 + 2 * k, j0 - 2 * k - 1, -2): print('   ' + ' '.join(f'{m[jj, ii]:6.1f}' for ii in range(i0 + 2 * k, i0 - 2 * k - 1, -2)))
b = B['1119093']; show2(samp(b, E, N), 1.8, 0.8, 'night 2, exposure 1119093, +-2.8" around the source (E +1.8, N +0.8), north up, east left, units: flux per 0.187" pixel at ZP 30')
show2(samp(B['1118979'], E, N, ref=b), 1.8, 0.8, 'night 1, exposure 1118979, same sky place')
show2(samp(B['1118978'], E, N, ref=b), 1.8, 0.8, 'night 1, exposure 1118978, same sky place')
b1 = B['1118979']; show2(samp(b1, E, N), 1.8, 0.8, 'night 1, exposure 1118979, around ITS source place (E +1.8, N +0.8)'); show2(samp(B['1119093'], E, N, ref=b1), 1.8, 0.8, 'night 2, exposure 1119093, same sky place as that')

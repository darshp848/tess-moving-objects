import sys, json, numpy as np, srch, pa
key, okey, occd, ra, dec = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
S = json.load(open(pa.D + f'lists/set_{key}.json'))
for x in S:
    if x['key'][4:10] == okey and x['ccd'] == occd:
        c = srch.Cut(x['lay'], x['id'], ra, dec, 60., True); X, Y = map(float, c.pix(ra, dec)); i, j = int(round(Y)), int(round(X)); print(x['key'], x['filt'], x['ccd'], 'pixel', X, Y); print('image minus sky, in sigma of the sky'); print(np.round((c.a - c.bg)[i - 7:i + 8, j - 7:j + 8] / np.median(c.sd)).astype(int)); print('quality flags'); print(c.q[i - 7:i + 8, j - 7:j + 8] if c.q is not None else None)

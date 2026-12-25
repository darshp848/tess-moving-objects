"""Information only, after the fact: zero point of the B image of 2001 from Pan-STARRS g and r of stars (B = g + 0.22 + 0.2 (g - r), rough), against the rough one from Gaia G used in job3.py."""
import job3, requests, csv, io, numpy as np
C, b = job3.load('cfht-602495'); r = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': 329.366, 'dec': -7.6, 'radius': .1, 'nDetections.gte': 5, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag]', 'pagesize': 20000}, headers={'User-Agent': 'astro-research-client/1.0'}, timeout=90); T = np.array([[float(v or -999) for v in x[:4]] for x in list(csv.reader(io.StringIO(r.text)))[1:]]); T = T[(T[:, 2] > 17.5) & (T[:, 2] < 21) & (T[:, 3] > 10)]; z = []
for a, d, g, q in T:
    v = C.at(a, d, .6) if 20 < C.pix(a, d)[0][0] < 2000 and 20 < C.pix(a, d)[0][1] < 4000 else None
    if v and v > 20: z.append(g + .2 * (g - q) + .22 + 2.5 * np.log10(v * C.sd / C.flux1 / C.exp))
z = np.array(z); zp = np.median(z); print('stars', len(z), 'zero point used %.2f, from Pan-STARRS %.2f, scatter %.2f' % (C.zp, zp, 1.48 * np.median(abs(z - zp))), 'B of the source %.2f' % (zp - 2.5 * np.log10(22.4 * C.sd / C.flux1 / C.exp)))

"""Zero points from Gaia DR3 stars (G and BP-RP turned into SDSS-like g, r with the Gaia documentation polynomials, written from memory) for images where my header-based magnitudes differ from the record."""
import sys, csv, io, numpy as np; sys.path.insert(0, '/root/work/rev'); import dec
POLY = {'g': lambda x: -(0.13518 - 0.46245 * x - 0.25171 * x**2 + 0.021349 * x**3), 'r': lambda x: -(-0.12879 + 0.24662 * x - 0.027464 * x**2 - 0.049465 * x**3), 'i': lambda x: -(-0.29676 + 0.64728 * x - 0.10141 * x**2)}
U = [('p3', '190601g', 'ls-dr11', 'decam-860520-S18', 289.283923, -39.355756, 23.06), ('p3', '190607g', 'ls-dr11', 'decam-863154-N16', 289.127914, -39.420210, 23.06), ('p3', '190731r', 'ls-dr11', 'decam-880890-S31', 287.364351, -39.747070, 22.15),
     ('p1', '180713g', 'ls-dr11', 'decam-754681-N3', 290.010837, -38.829492, 22.04), ('p1', '190606g', 'ls-dr11', 'decam-862704-S6', 293.816377, -38.594054, 22.06), ('p1', '230617r', 'ls-dr11', 'decam-1215273-S5', 304.483469, -38.045210, None)]
for k, n, y, c, ra, de, rec in U:
    try:
        im = dec.Im(y, c); x, yy = im.xy(ra, de); st = im.stars(x, yy); im.tie(x, yy); b = im.band
        q = f"SELECT ra,dec,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},0.06)) AND phot_g_mean_mag<20.3 AND bp_rp IS NOT NULL"
        G = [r for r in csv.DictReader(io.StringIO(dec.http('https://gea.esac.esa.int/tap-server/tap/sync', dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q)).text))]
        sr, sd = im.w.all_pix2world(st[:, 0], st[:, 1], 0); cd = np.cos(np.radians(de)); zp = []
        for g in G:
            d = np.hypot((sr - float(g['ra'])) * cd, sd - float(g['dec'])) * 3600; j = np.argmin(d); col = float(g['bp_rp'])
            if d[j] < 0.6 and 0.5 < col < 1.6 and st[j, 2] > 0: zp.append(float(g['phot_g_mean_mag']) + POLY[b](col) + 2.5 * np.log10(st[j, 2]))
        zp = np.array(zp); z0 = np.median(zp); sc = 1.48 * np.median(abs(zp - z0)); m = im.measure(ra, de, 1.0)
        print(k, n, b, 'Gaia zero point %.3f +- %.3f (%d stars, scatter %.2f); header %.3f; object: %.2f (free width) %.2f (star width); record %s' % (z0, sc / np.sqrt(len(zp)), len(zp), sc, im.zp, m['mag_free'] - im.zp + z0, m['mag'] - im.zp + z0, rec), flush=True)
    except Exception as e: print(k, n, 'ERROR', str(e)[:200], flush=True)

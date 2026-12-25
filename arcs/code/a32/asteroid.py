"""Rule 8: known asteroids in the exposure against JPL Horizons at the header's middle time. The miss along the motion divided by the rate is the time error (plus: the header time is too early).
usage: asteroid.py c4d|cfht IMAGE out.json 'number' ...    c4d: chips of 8 March 2015 from the Data Lab cutout service; cfht: cutouts from CADC"""
import sys, os, io, json, re, urllib.request, urllib.parse, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pred, prep, requests; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; W = os.environ['W']; vf = W+'view.json'
def hor(n, stn, mid):
    jd = Time(mid).utc.jd; c = {'W84': 'W84@399', 'T14': 'T14@399'}[stn]
    q = dict(format='text', COMMAND=f"'{n};'", EPHEM_TYPE="'OBSERVER'", CENTER=f"'{c}'", TLIST=f"'{jd:.8f}'", QUANTITIES="'1,3,9,36'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'", CSV_FORMAT="'YES'")
    t = prep.get('https://ssd.jpl.nasa.gov/api/horizons.api', q).decode(); l = t.split('$$SOE')[1].split('$$EOE')[0].strip().split(','); v = [x.strip() for x in l]
    return float(v[3]), float(v[4]), float(v[5]), float(v[6]), v[7], float(v[-3]), float(v[-2])
def chip(img, ra, de, n):
    for e in [40]+[x for x in range(1, 62) if x != 40]: pass
def main():
    kind, img, out = sys.argv[1:4]; V = json.load(open(vf)); R = []
    if kind == 'c4d':
        r0 = [y for y in fits.open(W+f'vr_{img}_ooi_40.fits') if y.data is not None][0].header; mid = (Time(r0['DATE-OBS'])+float(r0['EXPTIME'])/172800).isot; stn = 'W84'
    else: h = fits.getheader(W+f'img/{img}.fits'); mid = (Time(h['DATE-OBS'].strip()+'T'+h['UTC-OBS'].strip().zfill(11))+float(h['EXPTIME'])/172800).isot; stn = 'T14'
    for n in sys.argv[4:]:
        ra, de, dra, dde, mag, sra, sde = hor(n, stn, mid); k = f'ast_{img}_{n}'; print(n, '%.6f %.6f' % (ra, de), 'rate', dra, dde, 'V', mag, 'JPL 3 sigma', sra, sde, flush=True)
        if kind == 'c4d':
            # which chip: the rough map of N10 gives the distance in chips; the extension list is searched from the nearest names
            ex = json.load(open(W+'exts.json')) if os.path.exists(W+'exts.json') else {}; best = [e for e, (w0, w1, hh) in ex.items() if False]
            def get(t, e): return prep.get('https://datalab.noirlab.edu/svc/cutout', dict(col='', siaRef=f'{img}_{t}_VR_v1.fits.fz', extn=e, POS=f'{ra},{de}', SIZE='0.02,0.02'))
            hit = None
            for e in ORDER(ra, de, img):
                b = get('ooi', e)
                if isinstance(b, str) or len(b) < 3000: continue
                x = [y for y in fits.open(io.BytesIO(b)) if y.data is not None][0]; px, py = map(float, WCS(x.header).all_world2pix(ra, de, 0, quiet=True)); print('   ext', e, x.header['EXTNAME'], '%.0f %.0f' % (px, py), flush=True)
                if 40 < px < 2006 and 40 < py < 4054: hit = e; break
            if hit is None: continue
            for t, m in (('ooi', 'image'), ('ood', 'dq'), ('oow', 'iv')):
                if t != 'ooi': x = [y for y in fits.open(io.BytesIO(get(t, hit))) if y.data is not None][0]
                fits.HDUList([fits.PrimaryHDU(header=x.header if m != 'image' else x.header), fits.ImageHDU(np.maximum(x.data, 0) if m == 'iv' else x.data, x.header)]).writeto(W+f'img/{k}_{m}.fits', overwrite=True)
            H = fits.getheader(W+f'img/{k}_image.fits', 1); cr, cd = map(float, WCS(H).all_pix2world(1023, 2047, 0)); V[k] = dict(id=k, field=k, chip=H['EXTNAME'].strip(), stn=stn, band='r', gain=float(H.get('GAINA') or 4), scale=.262, persec=False, lay='datalab', sat=.6*float(H.get('SATURATE') or 4e4), ra=ra, dec=de, target=n)
        else:
            p = W+f'img/{k}.fits'
            if not os.path.exists(p):
                b = prep.get(f"https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{img}.fits.fz&CIRCLE={ra:.5f}%20{de:.5f}%200.05")
                if isinstance(b, str): print('  ', b); continue
                open(p, 'wb').write(b)
            best = None
            for x in fits.open(p)[1:]:
                if x.data is None: continue
                a, c = map(float, WCS(x.header).all_world2pix(ra, de, 0)); e = min(a, x.data.shape[1]-a, c, x.data.shape[0]-c); best = max(best or (-1e9,), (e, x.name))
            print('   edge', best); 
            if best[0] < 60: continue
            V[k] = dict(id=k, field=k, cfht=True, chip=best[1], stn=stn, band='i', sat=30000, scale=.186, ra=ra, dec=de, target=n); cr, cd = ra, de
        prep.cats(k, cr, cd, .24 if kind == 'c4d' else .12); V[k]['jpl'] = dict(rate=[dra, dde], V=mag, s3=[sra, sde]); json.dump(V, open(vf, 'w'), indent=0); R.append(k)
    import importlib, m1; res = []
    for k in R:
        try: f, o = m1.measure(k)
        except Exception as x: print(k, repr(x)[:200]); continue
        if 'error' in o: print(k, o['error']); continue
        v = np.array(m1.VIEW[k]['jpl']['rate'])/3600; s = np.hypot(*v); u = v/s; d = np.array([o['off_e'], o['off_n']]); r = dict(image=img, body=m1.VIEW[k]['target'], V=m1.VIEW[k]['jpl']['V'], sn=round(float(o['sn']), 1), rate_arcsec_h=round(float(s*3600), 1), trail_arcsec=round(float(s*o['exptime']), 2), along=round(float(d@u), 3), across=round(float(d@[-u[1], u[0]]), 3), err=round(float(np.mean(o['rms'])), 3), jpl_3sigma=m1.VIEW[k]['jpl']['s3'], time_error_s=round(float(d@u/s), 1), time_err_s=round(float(np.mean(o['rms'])/s), 1), width=round(float(o['width'] or 0), 2)); res.append(r); print(r, flush=True)
    json.dump(res, open(W+'out/'+sys.argv[3], 'w'), indent=1)
def ORDER(ra, de, img):
    """extensions sorted by the distance of the chip center in the known layout of DECam (N10 of this exposure as anchor)"""
    H = [y for y in fits.open(W+f'vr_{img}_ooi_40.fits') if y.data is not None][0].header; x, y = map(float, WCS(H).all_world2pix(ra, de, 0, quiet=True)); dx, dy = x-1023, y-2047
    # rows of DECam (ccd names, step 2250 px in x), chips in a row step 4250 px in y; row and place are found from two chips measured before: N4 is one row up, N9 and N11 one chip beside
    row = [('N29', 'N30', 'N31'), ('N25', 'N26', 'N27', 'N28'), ('N20', 'N21', 'N22', 'N23', 'N24'), ('N14', 'N15', 'N16', 'N17', 'N18', 'N19'), ('N8', 'N9', 'N10', 'N11', 'N12', 'N13'), ('N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7'), ('S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7'), ('S8', 'S9', 'S10', 'S11', 'S12', 'S13'), ('S14', 'S15', 'S16', 'S17', 'S18', 'S19'), ('S20', 'S21', 'S22', 'S23', 'S24'), ('S25', 'S26', 'S27', 'S28'), ('S29', 'S30', 'S31')]
    pos = {}
    for i, r in enumerate(row):
        for j, n in enumerate(r): pos[n] = ((i-4)*-SIGN[0]*2250, ((j-(len(r)-1)/2)-(2-2.5))*4250*SIGN[1])
    order = sorted(pos, key=lambda n: max(abs(pos[n][0]-dx)/1023, abs(pos[n][1]-dy)/2047))[:3]; E = EXT; return [E[n] for n in order if n in E]
SIGN = (1, 1); EXT = {}
if __name__ == '__main__':
    # extension numbers of the calibrated 2015 files, read from the names the service returned (S1 = 24, S11 = 21, S18 = 16, S23 = 10, N24 = 54)
    EXT = {**{f'N{i}': 30+i for i in range(1, 30)}, 'N31': 60, **{f'S{i}': 23+i for i in range(1, 8)}, **{f'S{i}': 10+i for i in range(8, 14)}, **{f'S{i}': i-2 for i in range(14, 20)}, **{f'S{i}': i-13 for i in range(20, 25)}, **{f'S{i}': i-22 for i in range(25, 29)}}
    main()

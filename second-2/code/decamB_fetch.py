"""Fetch DECam single-CCD images and comparison data for the decamB places.
Usage: python3 -I decamB_fetch.py DATADIR.  At most 2 requests at a time per host."""
import sys, os, re, json, time, requests
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1]
UA = {'User-Agent': 'python-astro-client/1.0'}
V = 'https://www.legacysurvey.org/viewer/'
P = {  # id: (expnum, ccd, band, ra, dec, date)
 'M03': (289885, 'N19', 'g', 163.68476, -4.60121), 'M05': (289629, 'N19', 'g', 163.72632, -4.61035),
 'M08': (289711, 'N19', 'g', 163.71899, -4.60836), 'M20': (289670, 'N19', 'g', 163.72302, -4.60924),
 'M26': (289797, 'N19', 'g', 163.69205, -4.60342), 'M32': (289843, 'N19', 'g', 163.68865, -4.60267),
 'M04': (414278, 'N14', 'r', 162.15485, -6.75277), 'M28': (414278, 'N14', 'r', 162.15746, -6.74423),
 'M06': (193623, 'N20', 'z', 164.40651, -2.39203), 'M16': (193623, 'N20', 'z', 164.40302, -2.38478),
 'M07': (420185, 'N1', 'i', 161.66778, -6.65427), 'M10': (420185, 'N1', 'i', 161.65756, -6.65676),
 'M24': (420184, 'N1', 'i', 161.65737, -6.65655),
 'M11': (286349, 'S5', 'g', 164.20403, -4.69605), 'M19': (286349, 'S5', 'g', 164.1982, -4.69359)}

def get(url, fn, tries=3, timeout=120, **kw):
    if os.path.exists(fn) and os.path.getsize(fn) > 0:
        return True
    for k in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=timeout, **kw)
            if r.status_code == 200:
                open(fn + '.part', 'wb').write(r.content); os.rename(fn + '.part', fn); return True
            print('status', r.status_code, url, flush=True)
            if r.status_code in (403, 404): return False
        except Exception as e:
            print('err', e, url, flush=True)
        time.sleep(3 * (k + 1))
    return False

def explist(pid):
    e, c, b, ra, dec = P[pid]
    out = []
    for cut in ('', '&cut'):
        fn = f'{D}/exp_{pid}{"_cut" if cut else ""}.html'
        get(f'{V}exposures/?ra={ra}&dec={dec}&size=100&layer=ls-dr10{cut}', fn, timeout=90)
        if not os.path.exists(fn): continue
        t = open(fn).read()
        for blk in t.split('<tr>')[2:]:
            m = re.search(r'decam (\w+) (\d+) (\w+)</a>, ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\)', blk)
            m2 = re.search(r'observed ([\d-]+) @ ([\d:.]+) = MJD ([\d.]+)', blk)
            if m and m2:
                out.append(dict(band=m.group(1), expnum=int(m.group(2)), ccd=m.group(3), exptime=float(m.group(4)),
                                x=int(m.group(5)), y=int(m.group(6)), date=m2.group(1), time=m2.group(2),
                                mjd=float(m2.group(3)), cut='(cut)' in blk))
    seen = {}
    for o in out: seen[(o['expnum'], o['ccd'])] = o
    return list(seen.values())

def main():
    with ThreadPoolExecutor(2) as ex:
        lists = dict(zip(P, ex.map(explist, P)))
    near = {'g': 'gr', 'r': 'rgi', 'i': 'irz', 'z': 'zi'}
    jobs = set(); plan = {}
    for pid, (e, c, b, ra, dec) in P.items():
        L = lists[pid]
        me = [o for o in L if o['expnum'] == e]
        mjd0 = me[0]['mjd'] if me else None
        plan[pid] = dict(target=me[0] if me else None, others=[], all=L)
        jobs.add((e, c, b))
        if mjd0 is None: continue
        cand = [o for o in L if abs(o['mjd'] - mjd0) > 20 / 24. and o['band'] in near[b]
                and 30 < o['x'] < 2016 and 30 < o['y'] < 4064]
        # depth score: exposure time, same band first
        cand.sort(key=lambda o: (o['band'] != b, -o['exptime']))
        chosen = []; nights = set()
        for o in cand:
            n = round(o['mjd'] - 0.5)
            if n in nights: continue
            chosen.append(o); nights.add(n)
            if len(chosen) == 3: break
        plan[pid]['others'] = chosen
        for o in chosen: jobs.add((o['expnum'], o['ccd'], o['band']))
    json.dump(plan, open(f'{D}/plan.json', 'w'), indent=1)
    print('ccd jobs', len(jobs), flush=True)
    def ccd(j):
        e, c, b = j
        ok = get(f'{V}image-data/ls-dr10/decam-{e}-{c}-{b}', f'{D}/im_{e}_{c}.fits.gz')
        ok2 = get(f'{V}dq-data/ls-dr10/decam-{e}-{c}-{b}', f'{D}/dq_{e}_{c}.fits.gz')
        print('got', j, ok, ok2, time.strftime('%H:%M:%S', time.gmtime()), flush=True)
    # targets first
    order = sorted(jobs, key=lambda j: j[0] not in [v[0] for v in P.values()])
    with ThreadPoolExecutor(2) as ex: list(ex.map(ccd, order))
    def extras(pid):
        e, c, b, ra, dec = P[pid]
        d = 0.0015
        get(f'{V}ls-dr10/cat.json?ralo={ra-d}&rahi={ra+d}&declo={dec-d}&dechi={dec+d}', f'{D}/lscat_{pid}.json', timeout=60)
        get(f'{V}fits-cutout?ra={ra}&dec={dec}&layer=ls-dr10&pixscale=0.262&bands=griz&size=120', f'{D}/lsstack_{pid}.fits', timeout=90)
    with ThreadPoolExecutor(2) as ex: list(ex.map(extras, P))
    def ps(pid):
        e, c, b, ra, dec = P[pid]
        get(f'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv?ra={ra}&dec={dec}&radius=0.002', f'{D}/ps1stack_{pid}.csv', timeout=60)
        get(f'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?ra={ra}&dec={dec}&radius=0.12&nDetections.gt=5&columns=[raMean,decMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,iMeanKronMag]', f'{D}/ps1mean_{e}_{c}.csv', timeout=120)
    with ThreadPoolExecutor(2) as ex: list(ex.map(ps, P))
    def gaia(pid):
        e, c, b, ra, dec = P[pid]
        fn = f'{D}/gaia_{e}_{c}.csv'
        if os.path.exists(fn): return
        q = ("SELECT source_id,ra,dec,pmra,pmdec,ref_epoch,phot_g_mean_mag,ruwe FROM gaiadr3.gaia_source "
             f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.33)) AND phot_g_mean_mag<21")
        for k in range(3):
            try:
                r = requests.post('https://gea.esac.esa.int/tap-server/tap/sync', headers=UA, timeout=120,
                                  data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q))
                if r.status_code == 200 and r.text.startswith('source_id'):
                    open(fn, 'w').write(r.text); return
                print('gaia status', r.status_code, r.text[:200], flush=True)
            except Exception as ex_: print('gaia err', ex_, flush=True)
            time.sleep(4)
    with ThreadPoolExecutor(2) as ex: list(ex.map(gaia, P))
    print('DONE', flush=True)
main()

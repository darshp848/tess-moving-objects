"""Retry the Gaia DR3 cone queries that the ESA server refused (503 overloaded). One request at a time."""
import sys, os, time, requests
D = sys.argv[1]
UA = {'User-Agent': 'python-astro-client/1.0'}
need = {'289885_N19': (163.68476, -4.60121), '289711_N19': (163.71899, -4.60836), '414278_N14': (162.156, -6.748),
        '193623_N20': (164.405, -2.388), '286349_S5': (164.201, -4.695), '289629_N19': (163.72632, -4.61035),
        '289670_N19': (163.72302, -4.60924), '289797_N19': (163.69205, -4.60342), '289843_N19': (163.68865, -4.60267),
        '420185_N1': (161.66778, -6.65427), '420184_N1': (161.65737, -6.65655)}
for rnd in range(40):
    left = [k for k in need if not os.path.exists(f'{D}/gaia_{k}.csv')]
    if not left: break
    for k in left:
        ra, dec = need[k]
        q = ("SELECT source_id,ra,dec,pmra,pmdec,ref_epoch,phot_g_mean_mag,ruwe FROM gaiadr3.gaia_source "
             f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.33)) AND phot_g_mean_mag<21")
        try:
            r = requests.post('https://gea.esac.esa.int/tap-server/tap/sync', headers=UA, timeout=90,
                              data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q))
            if r.status_code == 200 and r.text.startswith('source_id'):
                open(f'{D}/gaia_{k}.csv', 'w').write(r.text); print('ok', k, flush=True)
            else: print('status', r.status_code, k, flush=True)
        except Exception as e: print('err', k, str(e)[:80], flush=True)
        time.sleep(4)
print('END', flush=True)

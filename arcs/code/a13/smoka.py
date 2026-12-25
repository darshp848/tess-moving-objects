"""Lists of the SMOKA archive (Subaru, Kiso, others) near the path of A13, year by year; keeps exposures whose center is within the camera radius of the predicted place on that date."""
import csv, json, re, sys, time, urllib.parse, urllib.request, numpy as np; from astropy.time import Time
P = list(csv.DictReader(open(__import__('pathlib').Path(__file__).resolve().parents[2] / f"work/{__import__('os').environ.get('OBJ', 'A13')}_path.csv"))); T = Time([p['utc'] for p in P]).mjd; ra = np.array([float(p['ra']) for p in P]); de = np.array([float(p['dec']) for p in P])
RAD = dict(SUP=.36, HSC=.9, FCS=.1, KWF=1.7, KCD=.9, KCC=.6, CSD=.1, HWP=.2, HNR=.15, TRC=.1, MCT=.1, MTA=.2, MTO=.2, MCS=.1); out = []
def ask(y):
    k = np.array([p['utc'][:4] == str(y) for p in P]); a, b, c, d = ra[k].min()-1.8/.75, ra[k].max()+1.8/.75, de[k].min()-1.8, de[k].max()+1.8
    q = [('action', 'Search'), ('object', ''), ('resolver', 'SIMBAD'), ('coordsys', 'Equatorial'), ('equinox', 'J2000'), ('fieldofview', 'off'), ('RadOrRec', 'rectangle'), ('longitudeC', ''), ('latitudeC', ''), ('radius', '10.0'), ('longitudeF', '%.4f' % a), ('latitudeF', '%.4f' % c), ('longitudeT', '%.4f' % b), ('latitudeT', '%.4f' % d), ('date_obs', f'{y}-01-01..{y}-12-31'), ('exptime', ''), ('observer', ''), ('prop_id', ''), ('frameid', ''), ('exp_id', ''), ('dataset', ''), ('asciitable', 'Ascii'), ('frameorshot', 'Shot')]+[('instruments', i) for i in RAD]+[('obs_mod', 'IMAG'), ('data_typ', 'OBJECT'), ('obs_cat', 'Science Observation'), ('obs_cat', 'Engineering Observation'), ('bandwidth_type', 'FILTER'), ('band', '')]+[('dispcol', x) for x in 'FRAMEID DATE_OBS OBS_MODE DATA_TYPE OBJECT FILTER RA2000 DEC2000 UT_START EXPTIME EXP_ID'.split()]+[('orderby', 'DATE_OBS'), ('diff', '5000'), ('output_equinox', 'J2000'), ('from', '0')]
    return urllib.request.urlopen(urllib.request.Request('https://smoka.nao.ac.jp/fssearch', data=urllib.parse.urlencode(q).encode(), headers={'User-Agent': 'python-client'}), timeout=90).read().decode('utf8', 'replace')
if __name__ == '__main__':
    for y in (range(2000, 2027) if len(sys.argv) < 2 else map(int, sys.argv[1:])):
        try: t = ask(y)
        except Exception as e: print(y, 'ERROR', repr(e)[:150]); continue
        open(f"/tmp/w/{__import__('os').environ.get('OBJ', 'A13').lower()}/smoka_{y}.html", 'w').write(t); s = re.sub(r'<[^>]*>', '', t); print(y, len(t), [l for l in s.splitlines() if 'hit' in l.lower() or 'error' in l.lower() or 'match' in l.lower()][:4], flush=True); time.sleep(1)

"""addg.py KEY...: add the single passing place of res/KEY.json to ground.json (error 0.2 arcsec or FWHM/2.35/SN)"""
import sys, json, os; D = '/home/user/pairA_data/'; f = D + 'ground.json'; G = json.load(open(f)) if os.path.exists(f) else []
for k in sys.argv[1:]:
    R = json.load(open(D + f'res/{k}.json')); assert len(R['passed']) == 1, (k, len(R['passed'])); q = R['passed'][0]; G = [g for g in G if g['key'] != k]; G.append(dict(key=k, filt=R['filt'], jd=R['jd'], ra=q['ra'], dec=q['dec'], sn=q['sn'], mag=q['mag'], w=q['w'], sig=max(.2, R['fwhm'][0] / 2.35 / q['sn']), ccd=q['ccd']))
G.sort(key=lambda g: g['jd']); json.dump(G, open(f, 'w'), indent=1); print(len(G), 'places')

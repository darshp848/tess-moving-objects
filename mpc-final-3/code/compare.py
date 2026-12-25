"""The rule of tasks/mpc-final-3.md, applied to arcs/positions.json and second-2/positions.json. python compare.py ARCS SECOND OUT"""
import sys,json,math,datetime as D
a=json.load(open(sys.argv[1]));s=json.load(open(sys.argv[2]));S=[dict(p,sn=p.get('snr'),rms_ra=p.get('err_ra_arcsec'),rms_dec=p.get('err_dec_arcsec')) for p in s['places']]
T=lambda t:D.datetime.fromisoformat(t.rstrip('Z')[:26]);out=[]
for o in('A19','A32','A5','A24'):
    for p in a[o]['positions']:
        q=[x for x in S if x.get('utc_mid') and x.get('ra_deg') and x.get('rms_ra') and abs((T(x['utc_mid'])-T(p['utc_mid'])).total_seconds())<30 and abs(x['ra_deg']-p['ra_deg'])<.01]
        m=[x for x in S if str(p['expnum']) in json.dumps(x) or p['image'] in json.dumps(x)]
        if not q: out.append(dict(object=o,image=p['image'],result='no place in second-2',entry=[{k:v for k,v in x.items() if k in('id','image','label','sn','doubts','rule_fails')} for x in m]));continue
        x=q[0];e=[(x['ra_deg']-p['ra_deg'])*3600*math.cos(math.radians(p['dec_deg'])),(x['dec_deg']-p['dec_deg'])*3600];c=[math.hypot(p['rms_ra'],x['rms_ra']),math.hypot(p['rms_dec'],x['rms_dec'])];dt=(T(x['utc_mid'])-T(p['utc_mid'])).total_seconds()
        ok=x.get('label')=='seen' and x['sn']>=5 and all(abs(i)<=.15 and abs(i)<=3*j for i,j in zip(e,c)) and abs(dt)<=1
        out.append(dict(object=o,image=p['image'],id=x['id'],label=x.get('label'),rule_fails=x.get('rule_fails'),false_peak=x.get('false_peak_chance'),sn_first=p['sn'],sn_second=x['sn'],diff_E_N=[round(i,3) for i in e],sigma=[round(i/j,2) for i,j in zip(e,c)],dt=round(dt,3),errors_second=[x['rms_ra'],x['rms_dec']],doubts_second=x.get('doubts'),accepted_by_numbers=ok))
json.dump(out,open(sys.argv[3],'w'),indent=1);[print({k:v for k,v in r.items()}) for r in out]

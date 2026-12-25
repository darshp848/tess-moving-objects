import os,sys,json
S=os.environ['S']; sys.argv=['x',S+'/known/o_new.json',S+'/known/pos_new.json',S+'/known/work/'+os.environ['OUTN']+'','sky']
exec(open(S+'/known/code/services.py').read().split('\nnights = {}')[0]); H=json.load(open(S+'/known/work/hz_new.json')); O2={}
for i in map(int,os.environ['IDX'].split()):
    p=A['A36']['positions'][i]; r=skybot(p['utc_mid'],p['stn'],p['ra_deg'],p['dec_deg'],900,'field'); h=H['A36 '+p['utc_mid']]['136199 Eris']; c=h and skybot(p['utc_mid'],p['stn'],h[0],h[1],180,'eris'); O2[p['utc_mid']]=dict(field=r,eris=c); print(p['utc_mid'],r and (r['observer'],[(o['name'],o['sep'],o['rate_ra'],o['rate_dec'],o['mag']) for o in r['objects'][:2]]),'eris',c and [(o['name'],o['sep']) for o in c['objects'][:1]],flush=True); json.dump(O2,open(S+'/known/work/'+os.environ['OUTN']+'','w'))

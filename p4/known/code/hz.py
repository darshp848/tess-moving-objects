import sys,json,os
S=os.environ['S']; O=S+'/known/'; sys.argv=['x',O+'o.json',O+os.environ.get('POS','pos.json'),O+'work/hz_.json','jpl']
exec(open(S+'/known/code/services.py').read().split('\nnights = {}')[0])
H={}
for p in A['A36']['positions']:
    H['A36 '+p['utc_mid']]={n:horizons(c,p['utc_mid'],p['stn']) for n,c in (('136199 Eris','136199;'),('81298','81298;'))}; print(p['utc_mid'],H['A36 '+p['utc_mid']],flush=True)
json.dump(H,open(S+'/known/work/'+os.environ.get('HZ','hz.json')+'','w')); print(res['log'])

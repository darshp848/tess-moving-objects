"""(363977) 2005 UN165 near P4 on 11 September 2001: exact places from JPL Horizons for CFHT (568), against our places and the measured sources."""
import os,sys,json,numpy as np
S=os.environ['S']; sys.argv=['x',S+'/known/o_new.json',S+'/known/pos_new.json',S+'/known/work/x.json','jpl']
exec(open(S+'/known/code/services.py').read().split('\nnights = {}')[0]); R={}
for p in A['A36']['positions'][:2]:
    h=horizons('363977;',p['utc_mid'],'568'); u=core.unit(p['ra_deg'],p['dec_deg']); F=core.frame(u); f=lambda r,d: ((core.unit(r,d)-u)@F[:2].T*core.AS).round(2).tolist()
    m=[]
    try: m=[(q['sn'],q['mag'],f(q['ra'],q['dec'])) for q in json.load(open(os.environ['P4']+f'/first3_cfht-{p["exp"]}.json'))[f'cfht-{p["exp"]}']['sources']]
    except Exception as e: m=repr(e)
    R[p['exp']]=dict(time=p['utc_mid'],p4_place=[p['ra_deg'],p['dec_deg']],asteroid=h,asteroid_minus_p4_place_EN_arcsec=f(h[0],h[1]) if h else None,measured_source_minus_p4_place=m); print(p['exp'],R[p['exp']])
json.dump(R,open(S+'/known/work/un165.json','w'),indent=1); print(res['log'])

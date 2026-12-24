# Motion test for nights that span enough time: the same warps stacked sky-fixed (no shift) instead of along the predicted motion.
# A moving source loses S/N in the sky-fixed stack; a fixed source gains.
import json, numpy as np
import night as NT
from lib import *
R={(r['object'],r['night']):r for r in json.load(open('results.json'))}; N=nights(); out={}
for key,r in R.items():
    tp=[p for p in (r.get('target_peaks') or []) if p['ok'] or r['night']=='56293']
    if not tp: continue
    o=json.load(open(WORK+f'{key[0]}_{key[1]}.json')); T=np.array([w['T'] for w in o['warps']]); T0=np.array(o['T0'])
    span=float(np.hypot(*(T.max(0)-T.min(0)))*PX)
    if span<1.5: continue
    p=max(tp,key=lambda q:q['sn'])
    o2,S=NT.process(key[0],key[1],N[key],real=o,fixed=True)
    # track of the object through the sky-fixed frame
    best=-99
    for f in np.linspace(0,1,41):
        for Ti in (T.min(0)+f*(T.max(0)-T.min(0)),):
            pass
    vals=[]
    for w in o['warps']:
        x=p['x']+w['T'][0]-T0[0]; y=p['y']+w['T'][1]-T0[1]-S['y0']
        if 0<=int(round(y))<S['SN'].shape[0] and 0<=int(round(x))<S['SN'].shape[1]: vals.append(float(S['SN'][int(round(y)),int(round(x))]))
    out[f'{key[0]}_{key[1]}']=dict(track_length_arcsec=span,sn_moving_stack=p['sn'],sn_fixed_stack_along_track=vals,max_fixed=max(vals) if vals else None)
    print(key,r['filters'],'track %.1f" over the night; S/N along motion %.1f; sky-fixed stack read at the object place of each warp: %s'%(span,p['sn'],' '.join('%.1f'%v for v in vals)),flush=True)
json.dump(out,open(WORK+'motion.json','w'),indent=1)

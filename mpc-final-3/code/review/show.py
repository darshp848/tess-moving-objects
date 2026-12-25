import json,sys
for o in ('19','32','24'):
    t=open(f'rev/work/log_TMOA{o}.txt').read();i=t.find('{')
    try:
        d=json.JSONDecoder().raw_decode(t[i:])[0]
        for k in('joint','old'): print(o,k,{a:(round(b,4) if isinstance(b,float) else b) for a,b in d[k].items() if a!='elements'}, {a:round(b,4) for a,b in d[k]['elements'].items() if b is not None})
        for r in d['added_vs_old_orbit']: print(r)
    except Exception as e: print(o,'ERR',e,t[-300:])
    try:
        d=json.load(open(f'rev/work/fit_TMOA{o}.json'))
        for r in d['leave_night_out']: print('  LO',r['night'],r['n'],round(r['chance'],4),r['max_abs_z'],round(r['a'],3))
        for g in d['groups']: print('  G',{k:(round(v,2) if isinstance(v,float) else v) for k,v in g.items()})
        print('  worst joint resid',max(d['joint_resid_sigma'],key=lambda r:max(map(abs,r['z']))))
    except Exception as e: print('  no final yet')

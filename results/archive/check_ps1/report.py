# Tables for CHECK.md from results.json and aux/*.json
import json, numpy as np
R=json.load(open('results.json')); C={(c['object'],c['night']):c for c in json.load(open('aux/compare.json'))}
SF=json.load(open('aux/samefilter.json')); out=[]
P=out.append
for obj in ('s17','p4'):
    P(f'\n### {obj}: verdict per night\n')
    P('| night (MJD) | filters, warps used/listed | expected S/N | S/N found | verdict | dE, dN (") | false alarms | note |')
    P('|---|---|---|---|---|---|---|---|')
    for r in R:
        if r['object']!=obj: continue
        m=r.get('measure') or {}
        if 'n_used' not in r: P(f"| {r['night']} | {r['filters']}, 0/{r['n_listed']} | - | - | no decision | - | - | no good pixels at the place |"); continue
        note=r['reason']
        if r['verdict']=='pass':
            note='width %.2f x star; %.2f mag %s than predicted; static/night flux %.2f; %d warps at the peak'%(m['width_ratio'],abs(m['mag_minus_pred']),'fainter' if m['mag_minus_pred']>=0 else 'brighter',m['static_ratio'],m['n_warps_at_peak'])+('; SINGLE WARP' if m['single_warp'] else '')
        sn='%.1f'%m['sn'] if (m and r['verdict']=='pass') else ('max %.1f in ellipse'%r['max_sn_in_ellipse'])
        off='%+.2f±%.2f, %+.2f±%.2f'%(m['dE'],m['err_E'],m['dN'],m['err_N']) if (r['verdict']=='pass') else '-'
        P(f"| {r['night']} | {r['filters']}, {r['n_used']}/{r['n_listed']} | {r['exp_sn_pred_mag']} | {sn} | {r['verdict']} | {off} | {r['control_pass_all']}/{r['n_control']} | {note} |")
    P(f'\n### {obj}: positions of passing nights (Gaia DR3 frame at epoch, ICRS)\n')
    P('| mid UTC of reference exposure | RA (deg) | Dec (deg) | err E (") | err N (") | S/N | Gaia stars | same-filter deep stack: found / expected for a mover / night flux |')
    P('|---|---|---|---|---|---|---|---|')
    for r in R:
        if r['object']!=obj or r['verdict']!='pass': continue
        m=r['measure']; sf=SF.get(f"{obj}_{r['night']}",[])
        s='; '.join('%s %.2f / %.2f / %.2f'%(q['filter'],q['stack_A'],q['expected_if_mover'],q['night_A']) for q in sf if q.get('stack_A') is not None)
        P(f"| {m['utc']} | {m['ra']:.6f} | {m['dec']:+.6f} | {m['err_E']:.2f} | {m['err_N']:.2f} | {m['sn']:.1f} | {m['tie_nstar']} | {s} |")
P('\n### Comparison with the other measurement (theirs minus mine)\n')
P('Offsets from the predicted place of the input list were recomputed by me from both sets of RA, Dec. Sigma = their "sig" and my error added in quadrature.\n')
P('| object night | their S/N, use | my S/N, verdict | their dE,dN (") | my dE,dN (") | diff E,N (") | diff E,N (sigma) |')
P('|---|---|---|---|---|---|---|')
for k,c in C.items():
    if 'my_dE' in c and c['my_verdict']=='pass':
        P(f"| {k[0]} {k[1]} | {c['their_snr']:.1f}, {c['their_use']} | {c['my_snr']:.1f}, {c['my_verdict']} | {c['their_dE_recomputed']:+.2f}, {c['their_dN_recomputed']:+.2f} | {c['my_dE']:+.2f}, {c['my_dN']:+.2f} | {c['diff_E']:+.2f}, {c['diff_N']:+.2f} | {c['diff_E_sigma']:+.1f}, {c['diff_N_sigma']:+.1f} |")
    else:
        P(f"| {k[0]} {k[1]} | {c['their_snr']:.1f}, {c['their_use']} | max {c['my_max_sn_in_ellipse']}, {c['my_verdict']} | {c['their_dE_recomputed']:+.2f}, {c['their_dN_recomputed']:+.2f} | - | - | - |")
d=np.array([[c['diff_E'],c['diff_N'],c['diff_E_sigma'],c['diff_N_sigma']] for c in C.values() if 'my_dE' in c and c['my_verdict']=='pass'])
P('\n%d nights measured by both: mean difference %+.3f" E, %+.3f" N; scatter %.3f" E, %.3f" N; rms in sigma %.2f E, %.2f N; largest %.1f sigma.'%(len(d),d[:,0].mean(),d[:,1].mean(),d[:,0].std(),d[:,1].std(),np.sqrt((d[:,2]**2).mean()),np.sqrt((d[:,3]**2).mean()),np.abs(d[:,2:]).max()))
# sum over nights at the predicted place
for obj,skip in (('s17',['55523']),('p4',['55500'])):
    for name,sel in (('nights that do not pass',lambda v:v!='pass'),('all nights with data',lambda v:True)):
        a=[(r['sn_at_pred'],r['exp_sn_pred_mag']) for r in R if r['object']==obj and r.get('exp_sn_pred_mag') and r['night'] not in skip and sel(r['verdict'])]
        s=np.array([x[0] for x in a]); e=np.array([x[1] for x in a])
        P('\n%s, %s (%d, star-blended night %s left out): S/N read at the predicted place itself, no search, summed with weights = expected S/N: %.1f. Expected for the predicted magnitude: %.1f. Nights with a positive value: %d of %d.'%(obj,name,len(s),skip[0],(s*e).sum()/np.sqrt((e**2).sum()),np.sqrt((e**2).sum()),(s>0).sum(),len(s)))
open('tables.md','w').write('\n'.join(out)+'\n')
import collections; print(collections.Counter((r['object'],r['verdict']) for r in R)); print('\n'.join(out)[-1400:])

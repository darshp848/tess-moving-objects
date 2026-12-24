"""All numbers into results.json (run after compare.py, losses.py, sigmag.py, hybrid.py for both fields)."""
import json, os, glob, numpy as np
O = '/opt/b/search'; out = dict(written='2026-12-24', status='benchmark on two fields; planted objects; nothing here is a discovery', fields={})
J = lambda f: json.load(open(f)) if os.path.exists(f) else None
for n in ('s0010_1_4', 's0013_1_3'):
    c = J(f'{O}/{n}/compare.json')
    for p in c['programs'].values(): p['z_each'] = [round(v, 1) for v in p['z_each']]; p['complete'] = None if 'fwd_done' not in p.get('complete', {}) else p['complete']
    F = dict(headline=J(f'{O}/{n}/verdict.json'), region=J(f'/opt/b/data/{n}/region.json'), compare=c, losses=J(f'{O}/{n}/losses.json'), sigmaG_in_ours=J(f'{O}/{n}/sigmag.json'), kbmod_with_our_noise_unit_and_cuts={m: J(f'{O}/{n}/hybrid_{m}.json') for m in ('corr', 'corrnosg')}, ours_search_cost_region=J(f'{O}/{n}/ours_region_cost.json'), ours_seconds_whole_chip=J(f'{O}/{n}/ours_times.json'), kbmod_seconds={})
    for f in sorted(glob.glob(f'{O}/{n}/kbf_*.json')):
        T = J(f)['times']; F['kbmod_seconds'][os.path.basename(f)[4:-5]] = dict(tiles=len(T), images=T[0]['n_images'], velocities={t['key'].split('_')[0]: t['nvel'] for t in T}, wall_images=round(sum(t['prep_wall'] for t in T)), wall_search=round(sum(t['wall'] for t in T)), cpu_search=round(sum(t['cpu'] for t in T)), peak_mb=round(max(t['peak_mb'] for t in T)))
    out['fields'][n] = F
out['tess_tno_shift_stack'] = J(f'{O}/ts_result.json'); out['own_loop_check'] = J(f'{O}/own_check.json')
json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + '/results.json', 'w'), indent=1); print(os.path.getsize(os.path.dirname(os.path.abspath(__file__)) + '/results.json'))

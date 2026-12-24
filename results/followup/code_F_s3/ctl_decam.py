"""Control: a known object of similar brightness run through dF.test with a covariance like the target's."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O, hz, dF
des = sys.argv[1]; imgs = sys.argv[2].split(','); cov = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [[25., 0], [0, 4.]]
L = {q['file'][:17]: q for q in json.load(open(O.W / ('ls_list_' + des.replace(' ', '') + '.json')))}; res = []
for im in imgs:
    q = L[im]; p = hz.radec(des, [q['mjd'] + q['exptime'] / 172800], 'W84')[0]; r = dF.test(im, p[0], p[1], cov); r['V_jpl'] = p[2]; res.append(r)
    print(json.dumps({k: v for k, v in r.items() if k not in ('other_images',)}), flush=True)
json.dump(res, open(O.W / ('ctl_decam_' + des.replace(' ', '') + '_' + imgs[0] + '.json'), 'w'), indent=1)

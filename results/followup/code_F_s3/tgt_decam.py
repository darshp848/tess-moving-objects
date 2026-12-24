"""Target: section A of the rules. python tgt_decam.py FIT image[,image...] [tag]"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O, dF
fit = sys.argv[1]; imgs = sys.argv[2].split(','); tag = sys.argv[3] if len(sys.argv) > 3 else 'A'
P = json.load(open(O.W / 'pred_decam.json'))[fit]; res = []
for im in imgs:
    p = P[im]; r = dF.test(im, p['ra'], p['dec'], p['cov']); res.append(r)
    print(json.dumps({k: v for k, v in r.items() if k not in ('other_images',)}), flush=True)
    json.dump(res, open(O.W / f'tgt_decam_{tag}.json', 'w'), indent=1)

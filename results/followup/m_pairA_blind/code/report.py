import json,numpy as np,sys,os,re
S=json.load(open('sets.json'));C=json.load(open('control.json'));N=np.load('null.npz'); fm=float(N['A_freepeak'].max()); extra=json.load(open('notes.json')) if os.path.exists('notes.json') else {}
ps=[s for s in S if s['passA'] or s['passB']]; ps=[s for s in ps if s.get('free',99)>fm]; oA=sorted(S,key=lambda r:-np.nan_to_num(r['A'])); oB=sorted(S,key=lambda r:-np.nan_to_num(r['B'])); R=[]; w=R.append
w('# Blind check of 16 sets, 14 DECam images, 2014 to 2023\n'); w('24 December 2026. The rule was written before any set was measured: `rule.txt`. Code: that of blindA20, changes in `rule.txt`.\n'); w('## Result\n')
if ps: w(f"- **Set {ps[0]['set']} passes.**"+(' No other set passes.' if len(ps)==1 else ' Others that pass: '+str([p['set'] for p in ps[1:]])))
else: w('- **No set passes.**')
w(f"- Statistic A (point-like): best is set {oA[0]['set']} with {oA[0]['A']:.2f}, second set {oA[1]['set']} with {oA[1]['A']:.2f}. Limit {C['thr']['A']:.2f}.")
w(f"- Statistic B (5 arcsec aperture): best is set {oB[0]['set']} with {oB[0]['B']:.2f}, second set {oB[1]['set']} with {oB[1]['B']:.2f}. Limit {C['thr']['B']:.2f}.")
w(f"- Free-peak background (each image takes its own best peak): highest of 4000 is {fm:.2f}. Best set in the same test: set {max(S,key=lambda r:r['free'])['set']} with {max(r['free'] for r in S):.2f}.")
w('- Not compared with any list of known objects.\n'); w('## Control (before the sets)\n')
c=C['control'][0]; w(f"- Own path at E {c['offset'][0]:.1f}, N {c['offset'][1]:.1f} arcsec, planted S/N 6: A = {c['A']:.1f}, {c['n2']} of {c['n']} images at S/N 2 or more: {'found' if c['A']>C['thr']['A'] and 2*c['n2']>=c['n'] else 'NOT found'}. Shift right to {np.hypot(c['at'][0]-c['err'][0],c['at'][1]-c['err'][1]):.2f} arcsec.")
if 'point3' in C: w(f"- 30 more paths, point-like: S/N 3 found {C['point3'][2]}, S/N 4 found {C['point4'][2]}.")
w('\n## All sets\n'); w('p: larger of the two background fractions. n: images not masked. n2: images with S/N 2 or more. Free: free-peak value.\n'); w('| set | A | p | n | n2 | free | B | p | n | n2 | pass |'); w('|---|---|---|---|---|---|---|---|---|---|---|')
for s in S: w(f"| {s['set']} | {s['A']:.2f} | {s['pA']:.4f} | {s['A_n']} | {s['A_n2']} | {s['free']:.2f} | {s['B']:.2f} | {s['pB']:.4f} | {s['B_n']} | {s['B_n2']} | {'**yes**' if s in ps else 'no'} |")
res=dict(passes=[p['set'] for p in ps],limits=C['thr'],free_peak_max=fm,background={k:dict(trials=len(N[k]),median=float(np.median(N[k])),q999=float(np.quantile(N[k],.999)),max=float(N[k].max())) for k in N.files},control=C,sets=S)
if ps:
    s=ps[0]['set']; J=json.load(open(f'place2_{s}.json')); D=json.load(open(f'detail_{s}.json')); O=json.load(open(f'others_{s}.json')) if os.path.exists(f'others_{s}.json') else {}; f=D['stack_fit']['all']
    Rk=[r for r in D['images'] if 'place' in r]; m=D['common_shift']; er=[float(np.hypot(max(r['err'],r['err_planted']),.02)) for r in Rk]; rs=[[r['off_from_listed'][0]-m[0],r['off_from_listed'][1]-m[1]] for r in Rk]; c2=sum((x*x+y*y)/e/e for (x,y),e in zip(rs,er))
    w(f'\n## Set {s}, image by image\n'); w(f"Common shift E {m[0]:+.2f}, N {m[1]:+.2f} arcsec. Places from a star-shape fit in the image. Error per axis: larger of the fit error and the scatter of 30 planted sources. Residual: measured minus listed after the shift. Extra width: Gaussian FWHM beyond the star shape, with chi2 gain for 3 more numbers.\n")
    w('| image | band | RA | Dec | error " | S/N | magnitude | star FWHM " | extra width " (gain) | residual E, N " | other nights: S/N of their median; highest single S/N within 0.5" (exposures) |'); w('|---|---|---|---|---|---|---|---|---|---|---|')
    for r,e,x,q in zip(Rk,er,rs,J['rows']):
        o=O.get(r['image'],[]); w(f"| {r['image'][4:]} | {r['band']} | {r['place'][0]:.5f} | {r['place'][1]:.5f} | {e:.2f} | {r['SN']:.1f} | {r['mag']:.2f} ± {r['mag_err']:.2f} | {r['seeing_fwhm_header']:.2f} | {2.3548*r['extra_sig_major']:.1f} ({r['dchi2_wide']:.1f}) | {x[0]:+.2f}, {x[1]:+.2f} | {q['fixed_SN']:.1f}; {max(z[2] for z in o):.1f} ({len(o)}) |")
    w(f"\n- Residuals: chi2 {c2:.1f} for {2*len(Rk)-2} degrees of freedom, rms {np.sqrt(np.mean(np.array(rs)[:,0]**2)):.2f} by {np.sqrt(np.mean(np.array(rs)[:,1]**2)):.2f} arcsec. A second way (peak of the map after removal of fixed light) gives chi2 {J['chi2']:.0f} for {J['dof']}, same shift to 0.02 arcsec.")
    w(f"- Width of the sum of images: extra FWHM {f['extra_fwhm_major']:.1f} by {f['extra_fwhm_minor']:.1f} arcsec (not significant), chi2 gain over a point {f['dchi2_point_vs_wide']:.0f}.")
    res.update(best_set=dict(places=J,first_fit=D,other_nights=O))
for t in extra.get('set',[]): w('- '+t)
w('\n## Tries, failures, not checked\n')
for t in extra.get('end',[]): w('- '+t)
open('REPORT.md','w').write('\n'.join(R)+'\n'); json.dump(res,open('result.json','w'),default=float); print(len(R))

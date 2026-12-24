"""After the result, not part of the rule: checks of what the numbers can and cannot say. Usage: extra.py WORKDIR RESULT.json"""
import sys,json,glob,numpy as np
W=sys.argv[1]; J=json.load(open(sys.argv[2])); LI={(o['image'],o['name']):o for o in json.load(open(W+'/dat/list.json'))}; R={(e['image'],e['name']):e for f in glob.glob(W+'/dat/res_*.json') for e in json.load(open(f))}
X={}; nm=lambda r:next(k[1] for k in LI if k[0]==r['image'] and r['asteroid'].endswith(k[1])); rows=[r for r in J['rows'] if 'dt_s' in r and not r['thrown_out']]
# 1. common part of the error (colour, plate): how large would a colour error of 0.2 mag be in seconds, along the motion, image by image
print('image, time shift in s for asteroids 0.2 mag redder in colour than assumed; dt without/with colour freedom')
X['colour']={}
for im,v in J['images'].items():
    g=[r for r in rows if r['image']==im]; A=[]
    for r in g:
        e=R[(im,nm(r))]; o=LI[(im,nm(r))]; q=o['jpl']; c=np.cos(np.radians(q['dec'][1])); u=np.array([(q['ra'][2]-q['ra'][0])*c,q['dec'][2]-q['dec'][0]]); u/=np.hypot(*u); col=np.array([(e['A']['color_'+x]+e['B']['color_'+x]*(1.6))/2 for x in 'EN']); A.append((col.tolist(),float(col@u*.2/o['rate']),r['offset_E_N'],r['error_E_N']))
    # fit one offset in colour (mag of BP-RP) plus one time error to the E and N offsets of the image
    M=[];y=[]
    for r,a in zip(g,A):
        o=LI[(im,nm(r))]; q=o['jpl']; c=np.cos(np.radians(q['dec'][1])); vv=np.array([(q['ra'][2]-q['ra'][0])*c,q['dec'][2]-q['dec'][0]])*3600/r['exptime_s']
        for i in(0,1): M.append([vv[i]/r['error_E_N'][i],a[0][i]/r['error_E_N'][i]]); y.append(r['offset_E_N'][i]/r['error_E_N'][i])
    M=np.array(M+[[0,1/.2]]); y=np.array(y+[0]); C=np.linalg.inv(M.T@M); p=C@M.T@y; X['colour'][im]=dict(filter=g[0]['filter'],mean_colour_term_E_N_per_mag=np.mean([a[0] for a in A],0).tolist(),seconds_for_0p2_mag=float(np.median([a[1] for a in A])),dt_with_common_colour_error=float(p[0]),err=float(C[0,0]**.5),colour_mag=float(p[1]),mean_offset_E_N=np.average([a[2] for a in A],0,weights=1/np.array([a[3] for a in A])**2).tolist())
    print(im,g[0]['filter'],{k:(np.round(z,3).tolist() if not isinstance(z,str) else z) for k,z in X['colour'][im].items()})
# 2. pairs: same asteroid in two exposures of one night, JPL error cancels
X['pairs']={}
for a,b in (('170329_051349','170329_051504'),('180314_062626','180314_062753'),('210601_010217','210601_010557')):
    P=[(r['asteroid'],s['dt_s']-r['dt_s'],np.hypot(*[np.sqrt(max(t['along_err']**2-np.mean(np.square(t['jpl_sigma'])),1e-6))/(t['rate_arcsec_per_h']/3600) for t in(r,s)])) for r in rows for s in rows if r['image']==a and s['image']==b and r['asteroid']==s['asteroid']]
    d,e=np.array([p[1:] for p in P]).T; X['pairs'][a+' to '+b]=dict(n=len(P),second_minus_first_s=float((d/e**2).sum()/(1/e**2).sum()),err=float((1/e**2).sum()**-.5)); print(a,b,X['pairs'][a+' to '+b],[(p[0],round(float(p[1]),1),round(float(p[2]),1)) for p in P])
# 3. the control as plain arithmetic: main measurement against the JPL place half an exposure later, for every asteroid
X['control_arithmetic']={}
for im in J['images']:
    t=[];s=[]
    for r in rows:
        if r['image']!=im: continue
        q=LI[(im,nm(r))]['jpl']; c=np.cos(np.radians(q['dec'][1])); v=np.array([(q['ra'][2]-q['ra'][0])*c,q['dec'][2]-q['dec'][0]])*3600; d=np.array([(r['ra_deg']-q['ra'][2])*c,r['dec_deg']-q['dec'][2]])*3600; t.append(d@v/(v@v)*r['exptime_s']); s.append(r['dt_err_s'])
    w=1/np.square(s); X['control_arithmetic'][im]=dict(dt_s=float((w*t).sum()/w.sum()),err=float(w.sum()**-.5),sigmas=float(abs((w*t).sum())/w.sum()**.5))
print({k:np.round(list(v.values()),1).tolist() for k,v in X['control_arithmetic'].items()})
# 4. all images together, one common time error
t,s=(np.array([v[k] for v in X['colour'].values()]) for k in('dt_with_common_colour_error','err')); w=1/s**2; m=(t*w).sum()/w.sum(); X['common_dt_s']=[float(m),float(w.sum()**-.5),float((((t-m)/s)**2).sum()),len(t)]; print('common dt, err, chi2, n',X['common_dt_s'])
J['after_the_fact']=X; json.dump(J,open(sys.argv[2],'w'),indent=1)

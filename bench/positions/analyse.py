#!/usr/bin/env python3
"""Compare the codes with JPL's places. usage: analyse.py WORKDIR CODEDIR OUTDIR"""
import os; os.environ['OMP_NUM_THREADS']='1'
import sys,json,csv,glob,warnings,numpy as np
warnings.filterwarnings('ignore'); W=os.path.abspath(sys.argv[1]); CD=os.path.abspath(sys.argv[2]); O=os.path.abspath(sys.argv[3]); os.environ['MPC_CACHE']=W+'/s/shared/img/'; sys.path.insert(0,CD); sys.argv=['x']
import m24; from astropy.io import fits; from astropy.wcs import WCS; import re
L=list(csv.DictReader(open(W+'/list.csv'))); T={}
for f in glob.glob(W+'/hz/*.json'):
    for a in json.load(open(f))['got']: T[f"{a['num']}_{a['exp']}"]=a
OUT=json.load(open(W+'/out2.json')); OUT1=json.load(open(W+'/out.json')); FL=.02; MINSN=5.; rob=lambda v:1.4826*np.median(abs(v-np.median(v)))
def near(k,a):
    f=f"{W}/cat/ls_{a['exp']}_{a['num']}.fits"
    if not os.path.exists(f): return None
    d=fits.getdata(f,1)
    if d is None or len(d)==0: return []
    s=np.hypot((d['ra']-a['ra'])*np.cos(np.radians(a['dec'])),d['dec']-a['dec'])*3600; m=22.5-2.5*np.log10(np.maximum(d['flux_'+a['band']],1e-3)); return [(round(float(s[i]),2),round(float(m[i]),2)) for i in np.argsort(s) if s[i]<2]
R=[]
for l in L:
    k=l['id']; a=T[k]; cd=np.cos(np.radians(a['dec'])); d=lambda r,q:((r-a['ra'])*cd*3600,(q-a['dec'])*3600); n=near(k,a); q=dict(id=k,num=a['num'],image=l['image'],band=a['band'],V=a['V'],exptime=a['ex'],airmass=a['airmass'],jpl1s=[a['s3ra']/3,a['s3de']/3],trail=a['trail'],edge=a['edge'],near=n,blend=None if n is None else any(m<a['V']+2.5 for _,m in n),blend_strict=None if n is None else len(n)>0,meas={},why={})
    f=f'{W}/s/a24/res/{k}.json'; g=f'{W}/s/c2/{k}.json'
    if not(os.path.exists(f) and os.path.exists(g) and k in OUT and k in OUT1): q['pending']=1; print('pending',k); continue
    c1,c2,o=json.load(open(f)),json.load(open(g)),OUT[k]; q['fwhm']=c1.get('fwhm_as'); q['raw']=dict(C1=dict(sn=c1.get('sn'),chi2=c1.get('chi2'),width=c1.get('width'),flag=c1.get('flag_px'),n=c1.get('n_gaia')),C2=dict(sn=c2.get('sn'),chi2=c2.get('chi2'),width=c2.get('width_ratio')),OUT=dict(sn=o.get('sn'),chi2=o.get('chi2'),flags=o.get('flags'),n=o.get('n_ref'),spread=o.get('spread')))
    def put(nm,ok,why,r,dd,e,cen=None,tie=None):
        if ok: x,y=d(r,dd); q['meas'][nm]=dict(d=[float(x),float(y)],e=[float(v) for v in e],cen=cen,tie=tie)
        else: q['why'][nm]=why
    if 'ra' in c1 and c1['sn']>=MINSN: put('C1',1,'',c1['ra'],c1['dec'],c1['rms'],c1['cen'],c1['tie'])
    else: put('C1',0,c1.get('fail') or 'S/N %.1f'%c1.get('sn',0),0,0,0)
    if 'ra_deg' in c2 and 'fail' not in c2 and c2['sn']>=MINSN: put('C2',1,'',c2['ra_deg'],c2['dec_deg'],np.hypot([c2['rms_ra'],c2['rms_dec']],FL),[c2['centroid_e'],c2['centroid_n']],[c2['tie_e'],c2['tie_n']])
    else: put('C2',0,c2.get('fail') or 'S/N %.1f'%c2.get('sn',0),0,0,0)
    if 'ra' in o and o['sn']>=MINSN: put('OUT',1,'',o['ra'],o['dec'],o['err'],o['cen'],o['tie']); q['meas']['OUTf']=dict(q['meas']['OUT'],e=np.hypot(o['err'],FL).tolist()); q['meas']['OUTwin']=dict(d=[float(v) for v in d(o['ra_win'],o['dec_win'])],e=np.hypot(o['err'],FL).tolist())
    else: q['why']['OUT']=o.get('fail') or 'S/N %.1f'%o.get('sn',0)
    o1=OUT1[k]
    if 'ra' in o1 and o1['sn']>=MINSN: put('OUT_thresh1.5',1,'',o1['ra'],o1['dec'],np.hypot(o1['err'],FL))
    if 'C1' in q['meas'] and 'OUT' in q['meas']:   # swap of centroid and star tie
        hd=fits.Header.fromstring(re.sub(r'[^\x20-\x7e\n]',' ',open(f"{W}/ast2/{l['image']}/c2.head").read()),sep='\n'); w=WCS(hd); r,dd=w.all_pix2world(c1['x'],c1['y'],0); q['meas']['c1_in_scamp']=dict(d=[float(v) for v in d(r,dd)],e=c1['rms'])
        class F: w=WCS(fits.getheader(f"{W}/img/decam-{l['image']}_image.fits",1))
        S=np.load(f'{W}/s/a24/res/{k}_stars.npy'); r,dd=m24.sky(F,m24.tie(S,o['x'],o['y']),o['x'],o['y']); q['meas']['out_in_c1tie']=dict(d=[float(v) for v in d(r,dd)],e=c1['rms'])
    R.append(q)
def stat(Q,c,nb=4000,seed=1):
    if len(Q)<4: return dict(n=len(Q))
    D=np.array([q['meas'][c]['d'] for q in Q]); J=np.array([q['jpl1s'] for q in Q]); E=np.hypot(np.array([q['meas'][c]['e'] for q in Q]),J); rng=np.random.default_rng(seed)
    def S(i):
        d,e=D[i],E[i]; m=np.median(d,1); B_=len(d); p=abs(d/e).reshape(B_,-1); return np.c_[m,1.4826*np.median(abs(d-m[:,None]).reshape(B_,-1),1),(p<1).mean(1)*100,(p<2).mean(1)*100,np.percentile(p,68.27,axis=1),np.median(np.hypot(d[...,0],d[...,1]),1),np.median(e.reshape(B_,-1),1)]
    v=S(np.arange(len(D))[None])[0]; B=S(rng.integers(0,len(D),(nb,len(D)))); lo,hi=np.percentile(B,[2.5,97.5],0); r=dict(n=len(D))
    for i,nm in enumerate(['median_E','median_N','scatter','within1_pct','within2_pct','factor68','median_distance','median_error']): r[nm]=[round(float(z),4) for z in(v[i],lo[i],hi[i])]
    e0=np.array([q['meas'][c]['e'] for q in Q]); p0=abs(D/e0).ravel(); r['without_jpl_error']=dict(within1_pct=round(float((p0<1).mean()*100),1),within2_pct=round(float((p0<2).mean()*100),1),factor68=round(float(np.percentile(p0,68.27)),2)); p1=abs((D-np.median(D,0))/E).ravel(); r['offset_removed']=dict(within1_pct=round(float((p1<1).mean()*100),1),within2_pct=round(float((p1<2).mean()*100),1),factor68=round(float(np.percentile(p1,68.27)),2)); r['median_own_error']=round(float(np.median(e0)),4)
    r['mean_pull2']=round(float(np.sqrt(np.mean(np.clip(D/E,-5,5)**2))),2); r['over_0.3arcsec']=int((np.hypot(*D.T)>.3).sum()); return r
def pair(Q,a,b,nb=4000):
    if len(Q)<4: return None
    A,B=[np.array([q['meas'][c]['d'] for q in Q]) for c in(a,b)]; rng=np.random.default_rng(2); s=lambda d:1.4826*np.median(abs(d-np.median(d,-2,keepdims=True)).reshape(*d.shape[:-2],-1),-1); I=rng.integers(0,len(A),(nb,len(A))); rt=lambda i:s(B[i])/s(A[i]); X=rt(I); X=X[np.isfinite(X)]; h=np.median(np.hypot(*B.T)-np.hypot(*A.T)); return dict(n=len(A),ratio_scatter=[round(float(z),3) for z in(rt(np.arange(len(A))),*np.percentile(X,[2.5,97.5]))],diff_scatter=round(float(s(B)-s(A)),4),median_diff_distance=round(float(h),4),between=[round(float(v),4) for v in(*np.median(A-B,0),s(A-B))])
use=[q for q in R if q['blend'] is False]; com=[q for q in use if all(c in q['meas'] for c in('C1','C2','OUT'))]; cuts=dict(all=lambda q:1,V_under_22=lambda q:q['V']<22,V_over_22=lambda q:q['V']>=22,**{b:(lambda q,b=b:q['band']==b) for b in 'griz'})
J=dict(images=len(R),exposures=len({q['image'].split('-')[0] for q in R}),asteroids=len({q['num'] for q in R}),blends_left_out=len(R)-len(use),used=len(use),common=len(com),common_exposures=len({q['image'].split('-')[0] for q in com}),jpl_1sigma_median=float(np.median([q['jpl1s'] for q in com])),missed={},common_set={},own_set={},pairs={},swap={},strict_blend={})
for nm,c in cuts.items():
    Q=[q for q in use if c(q)]; J['missed'][nm]={k:dict(measured=sum(k in q['meas'] for q in Q),missed=sum(k not in q['meas'] for q in Q)) for k in('C1','C2','OUT','OUT_thresh1.5')}; q2=[q for q in com if c(q)]; J['common_set'][nm]={k:stat(q2,k) for k in('C1','C2','OUT','OUTf','OUTwin')}; J['own_set'][nm]={k:stat([q for q in Q if k in q['meas']],k) for k in('C1','C2','OUT','OUTf','OUT_thresh1.5')}
    J['pairs'][nm]={'OUT_over_C1':pair(q2,'C1','OUT'),'OUT_over_C2':pair(q2,'C2','OUT'),'C2_over_C1':pair(q2,'C1','C2')}
sw=[q for q in com if 'c1_in_scamp' in q['meas']]; J['swap']={k:stat(sw,k) for k in('C1','c1_in_scamp','out_in_c1tie','OUT')}; J['swap_pairs']={f'{b}_over_{a}':pair(sw,a,b) for a,b in(('C1','c1_in_scamp'),('C1','out_in_c1tie'),('OUT','c1_in_scamp'),('OUT','out_in_c1tie'))}
q3=[q for q in com if not q['blend_strict']]; J['strict_blend']={k:stat(q3,k) for k in('C1','C2','OUT','OUTf')}
q4=sorted(com,key=lambda q:max(q['jpl1s'])); q4=q4[:(len(q4)+1)//2]; J['half_with_smallest_jpl_error']=dict(jpl_1sigma_max=float(max(max(q['jpl1s']) for q in q4)),stats={k:stat(q4,k) for k in('C1','C2','OUT','OUTf')},pairs={'OUT_over_C1':pair(q4,'C1','OUT'),'OUT_over_C2':pair(q4,'C2','OUT'),'C2_over_C1':pair(q4,'C1','C2')})
J['misses']=[dict(id=q['id'],band=q['band'],V=q['V'],why=q['why']) for q in use if q['why']]
json.dump(J,open(O+'/results.json','w'),indent=1)
with open(O+'/table.csv','w') as f:
    f.write('asteroid,image,band,V,exptime_s,airmass,fwhm_arcsec,trail_arcsec,edge_px,jpl_1s_E,jpl_1s_N,blend,in_common_set,'+','.join(f'{c}_{x}' for c in('C1','C2','OUT') for x in('dE','dN','errE','errN','sn'))+',why_missed\n')
    for q in R:
        v=[q['num'],q['image'],q['band'],q['V'],q['exptime'],round(q['airmass'],2),round(q['fwhm'] or 0,2),round(q['trail'],2),round(q['edge']),*['%.3f'%z for z in q['jpl1s']],q['blend'],q in com]
        for c in('C1','C2','OUT'): m=q['meas'].get(c); s=q['raw'][c]['sn']; v+=(['%.4f'%z for z in m['d']+m['e']] if m else ['']*4)+['%.1f'%s if s else '']
        f.write(','.join(map(str,v))+',"'+'; '.join(f'{a}: {b}' for a,b in q['why'].items()).replace('"',"'")+'"\n')
json.dump(R,open(W+'/all.json','w'),indent=1)
print({k:J[k] for k in('images','exposures','blends_left_out','used','common','common_exposures','jpl_1sigma_median')}); 
for nm in cuts:
    print('==',nm,J['missed'][nm])
    for k,s in J['common_set'][nm].items():
        if s['n']>3: print('  %-6s n %d med %+.3f %+.3f scat %.4f [%.4f %.4f] w1 %.0f w2 %.0f fac %.2f [%.2f %.2f] err %.3f >0.3: %d | no jpl err w1 %.0f w2 %.0f fac %.2f own err %.3f'%(k,s['n'],s['median_E'][0],s['median_N'][0],*s['scatter'],s['within1_pct'][0],s['within2_pct'][0],*s['factor68'],s['median_error'][0],s['over_0.3arcsec'],s['without_jpl_error']['within1_pct'],s['without_jpl_error']['within2_pct'],s['without_jpl_error']['factor68'],s['median_own_error']))
    print('  pairs',{k:(v or {}).get('ratio_scatter') for k,v in J['pairs'][nm].items()})
print('half small jpl',J['half_with_smallest_jpl_error']['jpl_1sigma_max'],{k:(v['n'],v['scatter'],v['within1_pct'][0],v['factor68']) for k,v in J['half_with_smallest_jpl_error']['stats'].items()},J['half_with_smallest_jpl_error']['pairs']); print('strict',{k:(v['n'],v['scatter'][0]) for k,v in J['strict_blend'].items()}); print('swap'); [print('  %-14s med %+.3f %+.3f scat %.4f'%(k,s['median_E'][0],s['median_N'][0],s['scatter'][0])) for k,s in J['swap'].items() if s['n']>3]; print({k:v and v['ratio_scatter'] for k,v in J['swap_pairs'].items()})
for m in J['misses']: print('miss',m)

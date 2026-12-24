"""Steps 3 to 5: offsets, time errors, verdicts by the pushed rule. Usage: summ.py WORKDIR [OUT.json]"""
import sys,json,glob,numpy as np; from scipy.stats import chi2 as CH
W=sys.argv[1]; LI={(o['image'],o['name']):o for o in json.load(open(W+'/dat/list.json'))}; R=[e for f in sorted(glob.glob(W+'/dat/res_*.json')) for e in json.load(open(f))]; rows=[]
def off(p,q,i): c=np.cos(np.radians(q['dec'][i])); return np.array([(p[0]-q['ra'][i])*c*3600,(p[1]-q['dec'][i])*3600])
for e in R:
    o=LI[(e['image'],e['name'])]; q=o['jpl']; r=dict(image=e['image'],asteroid=((e['num']+' ') if e['num']!='-' else '')+e['name'],chip=e['chip'],filter=e['filter'],V=q['V'],exptime_s=e['exptime'],trail_arcsec=o['trail'],rate_arcsec_per_h=o['rate']*3600,thrown_out=e['reject'],snr=e['B']['snr'] if e['B'] else None,jpl_sigma=[q['s3'][0]/3,q['s3'][1]/3])
    if e['A'] and e['B']:
        a,b=e['A'],e['B']; m=((a['ra']+b['ra'])/2,(a['dec']+b['dec'])/2); d=off(m,q,1); AB=off((a['ra'],a['dec']),q,1)-off((b['ra'],b['dec']),q,1); c=np.cos(np.radians(q['dec'][1])); v=np.array([(q['ra'][2]-q['ra'][0])*c,q['dec'][2]-q['dec'][0]])*3600; u=v/np.hypot(*v); w=np.array([-u[1],u[0]])
        sm=np.array([np.sqrt(e['inj']['scatter'][i]**2+max(a['tie_'+x],b['tie_'+x])**2+(.2*abs(a['color_'+x]))**2+.01**2) for i,x in enumerate('EN')]); s=np.hypot(sm,r['jpl_sigma']); sa,sc=(np.sqrt((s**2*z**2).sum()) for z in(u,w))
        r.update(ra_deg=m[0],dec_deg=m[1],offset_E_N=d.tolist(),error_E_N=s.tolist(),measuring_error_E_N=sm.tolist(),A_minus_B=AB.tolist(),along=float(d@u),along_err=float(sa),across=float(d@w),across_err=float(sc),dt_s=float(d@u/o['rate']),dt_err_s=float(sa/o['rate']),dt_A=float(off((a['ra'],a['dec']),q,1)@u/o['rate']),dt_B=float(off((b['ra'],b['dec']),q,1)@u/o['rate']),injection_shift=e['inj']['shift'],injection_lost=e['inj']['lost'],flag_px=e.get('flag_px'))
        L=e['late']; pl=((L['A'][0]+L['B'][0])/2,(L['A'][1]+L['B'][1])/2) if L['A'] and L['B'] else None
        r['late_dt_s']=float(off(pl,q,2)@u/o['rate']) if pl else None
        g=o['geo']; r['offset_geocentre']=float(np.hypot(*off(m,g,1)))
    rows.append(r)
G=[r for r in rows if not r['thrown_out']]; out=dict(rows=rows,images={})
D=np.array([r['offset_E_N'] for r in G]); S=np.array([r['error_E_N'] for r in G]); z=(D/S).ravel(); x2=float((z**2).sum())
out['all']=dict(n=len(G),median_E_N=np.median(D,0).tolist(),chi2=x2,n_numbers=len(z),p=float(CH.sf(x2,len(z))),robust_scatter_of_pull=float(1.48*np.median(abs(z-np.median(z)))),geocentre_offset_arcsec=[min(r['offset_geocentre'] for r in G),max(r['offset_geocentre'] for r in G)]); al=out['all']; al['median_ok']=bool(max(abs(np.median(D,0)))<=.05); al['scatter_ok']=bool(al['p']>.01 and .6<=al['robust_scatter_of_pull']<=1.5)
al['along_median'],al['across_median']=(float(np.median([r[k] for r in G])) for k in('along','across'))
for im in sorted({r['image'] for r in rows}):
    g=[r for r in G if r['image']==im]
    if not g: out['images'][im]=dict(n=0,verdict='no decision'); continue
    t,s=(np.array([r[k] for r in g]) for k in('dt_s','dt_err_s')); w=1/s**2; m=(t*w).sum()/w.sum(); e=w.sum()**-.5; c2=(((t-m)/s)**2).sum(); lt=[(r['late_dt_s'],r['dt_err_s']) for r in g if r['late_dt_s'] is not None]; q=np.array(lt).reshape(-1,2); lm=float((q[:,0]/q[:,1]**2).sum()/(1/q[:,1]**2).sum()) if len(q) else None; le=float((1/q[:,1]**2).sum()**-.5) if len(q) else None
    out['images'][im]=dict(n=len(g),dt_s=float(m),dt_err_s=float(e),chi2_between=float(c2),p_between=float(CH.sf(c2,len(g)-1)) if len(g)>1 else None,verdict=('pass' if e<=3 else 'weak pass' if e<=5 else 'no decision') if abs(m)<=5 else 'fail' if abs(m)>3*e else 'no decision',late=dict(shift_s=g[0]['exptime_s']/2,n_found=len(q),dt_s=lm,dt_err_s=le,control_ok=bool(lm is not None and abs(lm)>5 and abs(lm)>=3*le)))
if len(sys.argv)>2: json.dump(out,open(sys.argv[2],'w'),indent=1)
for r in rows: print(r['image'],r['asteroid'][:18].ljust(18),r['chip'],'V%.1f'%r['V'],*(['S/N %.0f'%r['snr'],'dE %+.3f dN %+.3f'%tuple(r['offset_E_N']),'err %.3f %.3f'%tuple(r['error_E_N']),'A-B %+.3f %+.3f'%tuple(r['A_minus_B']),'along %+.3f across %+.3f'%(r['along'],r['across']),'dt %+.1f+-%.1f'%(r['dt_s'],r['dt_err_s']),'late',r['late_dt_s'] and round(r['late_dt_s'],1)] if 'dt_s' in r else []),r['thrown_out'] or '')
print(json.dumps(out['all'])); [print(k,json.dumps(v)) for k,v in out['images'].items()]

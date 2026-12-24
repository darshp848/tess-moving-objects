# Apply the written rules to the night files; write results.json and print the table.
import json, glob, os, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from lib import *
inp={ (e['object'],e['night'],os.path.basename(e['image'])):e for e in json.load(open(INP))}
N=nights(); rows=[]
for (obj,nt) in sorted(N):
    o=json.load(open(WORK+f'{obj}_{nt}.json')); r=dict(object=obj,night=nt,filters=o.get('filters'),n_listed=len(N[(obj,nt)]))
    if 'error' in o or o['at_pred']['nuse']==0 and o['ellipse_frac_covered']<0.5:
        r.update(verdict='no decision',reason='no good pixels at the predicted place'); rows.append(r); continue
    sf=WORK+f'{obj}_{nt}_static.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
    sp={q['k']:q for q in st.get('peaks',[])}
    for k,p in enumerate(o['peaks']):
        q=sp.get(k,{}); p['static']=q.get('static'); p['static_ratio']=q.get('ratio'); p['static_sn']=q.get('static_sn_max')
        p['R6']=None if q.get('static') is None else (not q['veto'])
    # R2 in the Gaia frame: the WCS of the warps is offset from Gaia (about -0.15" E, +0.17" N, mostly a half-pixel convention)
    gf=WORK+f'{obj}_{nt}_gaia.json'; g=json.load(open(gf)) if os.path.exists(gf) else {}
    pwa=[q for q in g.get('per_warp',[]) if q.get('n',0)>=5]
    if pwa: tieE=float(np.mean([q['dE'] for q in pwa])); tieN=float(np.mean([q['dN'] for q in pwa])); r['tie_source']='Gaia DR3, this night'
    else: tieE,tieN=-0.14,0.17; r['tie_source']='mean of other nights (no Gaia tie for this night)'
    r['tie_dE']=round(tieE,3); r['tie_dN']=round(tieN,3)
    semi,evec=np.array(o['semi_arcsec']),np.array(o['evec'])
    tg=[p for p in o['peaks'] if p['where'] in ('target','near') and in_ell(p['dE']-tieE,p['dN']-tieN,semi,evec)]
    r['peaks_in_wcs_ellipse_only']=sum(1 for p in o['peaks'] if p['where']=='target' and p not in tg)
    cp={}
    for p in o['peaks']:
        if p['where']=='control': cp.setdefault(p['ctrl'],[]).append(p)
    nc=o['n_control']; c15=sum(any(p['ok'] for p in v) for v in cp.values())
    c16=sum(any(p['ok'] and p['R6'] is not False for p in v) for v in cp.values())
    c_unknown=sum(any(p['ok'] and p['R6'] is None for p in v) for v in cp.values())
    f=c16/nc if nc else None
    r.update(n_used=o['nwarp'],dup_dropped=o['n_duplicate_cuts_dropped'],seeing=round(o['seeing_arcsec'],2),sn_at_pred=round(o['at_pred']['sn'],2),
             exp_sn_pred_mag=round(1/o['at_pred']['sigA'],2) if o['at_pred']['sigA'] else None,max_sn_in_ellipse=round(o['max_in_ellipse']['sn'],2),
             ellipse_covered=round(o['ellipse_frac_covered'],2),ellipse_all_warps=round(o['ellipse_frac_all_warps'],2),
             n_control=nc,control_pass_R1_5_7=c15,control_pass_all=c16,control_static_unknown=c_unknown,false_alarm=None if f is None else round(f,4),
             inject_A=o['inject']['A'],inject_frac=o['inject']['frac'],inject_n=o['inject']['n'],static_filter=st.get('static_filter'),static_error=st.get('error'),
             semi_arcsec=[round(v,2) for v in o['semi_arcsec']])
    r['target_peaks']=[{k:p.get(k) for k in ('sn','dE','dN','A','mag_minus_pred','fw_map','pixfrac','n_used','single','pull_max','sn_drop','R3','R4','R5','R7','R6','ok','static_ratio','static_sn','a_i','s_i','used','x','y')} for p in tg]
    good=[p for p in tg if p['ok']]
    full=[p for p in good if p['R6'] is True]
    if len(full)==1 and len(good)==1 and nc>=200 and f<=0.05:
        p=full[0]; r['verdict']='pass'; r['reason']='one peak passes R1-R7; false-alarm fraction %.4f'%f
    elif len(good)>1: r['verdict']='no decision'; r['reason']='several peaks pass'
    elif len(good)==1:
        p=good[0]
        if p['R6'] is False: r['verdict']='no decision'; r['reason']='the only peak is vetoed as a fixed source (static/night flux %.2f)'%p['static_ratio']
        elif p['R6'] is None: r['verdict']='no decision'; r['reason']='static image not readable at the place'
        elif nc<200: r['verdict']='no decision'; r['reason']='fewer than 200 control places (%d)'%nc
        else: r['verdict']='no decision'; r['reason']='false-alarm fraction %.3f > 0.05'%f
    else:
        why='' if not tg else ' ; peaks >=5 in area fail: '+', '.join('SN %.1f %s'%(p['sn'],'/'.join(k for k in ('R3','R4','R5','R7') if not p.get(k))) for p in tg)
        first=o['inject']['A']==1.0 and o['inject']['frac'] is not None and o['inject']['frac']>=0.8 and o['ellipse_frac_covered']>0.9
        r['verdict_first_rule']='fail' if first else 'no decision'
        if first and o['at_pred']['sigA'] and 1/o['at_pred']['sigA']>=6.5 and o['ellipse_frac_all_warps']>=0.9:
            r['verdict']='fail'; r['reason']='no peak passes; injected copies at predicted mag recovered %.0f%%'%(100*o['inject']['frac'])+why
        elif first:
            r['verdict']='no decision'; r['reason']='no peak passes; injections recovered %.0f%% elsewhere in the cut, but at the place the expected S/N is %.1f and only %.0f%% of the ellipse has all warps'%(100*o['inject']['frac'],1/o['at_pred']['sigA'] if o['at_pred']['sigA'] else 0,100*o['ellipse_frac_all_warps'])+why
        else:
            r['verdict']='no decision'; r['reason']='no peak passes; night too shallow or partly masked (injection recovery %.0f%%, ellipse covered %.0f%%)'%(100*(o['inject']['frac'] or 0),100*o['ellipse_frac_covered'])+why
    if good:
        p=max(good,key=lambda q:q['sn']); w0=o['warps'][0]
        e=inp[(obj,nt,w0['file'])]; W=WCS(fits.getheader(e['image']))
        ra,de=[float(v) for v in W.all_pix2world(p['x'],p['y'],0)]
        pw=[q for q,u in zip(g.get('per_warp',[]),p['used']) if u and q.get('n',0)>=5]
        m=dict(sn=round(p['sn'],2),A=round(p['A'],3),mag_minus_pred=round(p['mag_minus_pred'],2),dE_wcs=round(p['dE'],3),dN_wcs=round(p['dN'],3),
               width_ratio=round(p['fw_map']/(o['seeing_arcsec']/PX)/1.414,2),single_warp=p['single'],n_warps_at_peak=p['n_used'],
               jd_mid_utc=w0['jd'],utc=Time(w0['jd'],format='jd',scale='utc').isot,
               inj_sd_E=o['inject']['sd_dE'],inj_sd_N=o['inject']['sd_dN'],inj_bias_E=o['inject']['mean_dE'],inj_bias_N=o['inject']['mean_dN'],inj_A=o['inject']['A'],
               static_ratio=p['static_ratio'],static_sn=p['static_sn'])
        if pw:
            tE=float(np.mean([q['dE'] for q in pw])); tN=float(np.mean([q['dN'] for q in pw])); te=float(np.sqrt(np.mean([q['eE']**2+q['eN']**2 for q in pw])/2/len(pw)))
            te=max(te,0.02)
            m.update(tie_dE=round(tE,3),tie_dN=round(tN,3),tie_err=round(te,3),tie_nstar=int(np.mean([q['n'] for q in pw])),
                     ra=ra-tE/3600/np.cos(np.radians(de)),dec=de-tN/3600,dE=round(p['dE']-tE,3),dN=round(p['dN']-tN,3))
            if o['inject']['sd_dE']: m.update(err_E=round(float(np.hypot(o['inject']['sd_dE'],te)),3),err_N=round(float(np.hypot(o['inject']['sd_dN'],te)),3))
        else: m.update(ra_wcs_only=ra,dec_wcs_only=de,tie='none')
        r['measure']=m
    rows.append(r)
json.dump(rows,open('results.json','w'),indent=1)
for r in rows:
    m=r.get('measure',{})
    print(r['object'],r['night'],'%-8s'%r.get('filters'),'%-11s'%r['verdict'],'expSN %4s maxSN %5s'%(r.get('exp_sn_pred_mag'),r.get('max_sn_in_ellipse')),
          ('SN %.1f dE %+.2f dN %+.2f +-%.2f/%.2f A %.2f stat %.2f fa %s/%s'%(m['sn'],m.get('dE',9),m.get('dN',9),m.get('err_E') or 9,m.get('err_N') or 9,m['A'],m['static_ratio'] if m['static_ratio'] is not None else 9,r['control_pass_all'],r['n_control'])) if m else '',
          '|',r['reason'][:110])

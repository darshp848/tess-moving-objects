# Compare my night positions with results/archive/{s17,p4}_ps1_night_positions.json (read only after results.json was written).
import json, numpy as np
from lib import *
R={(r['object'],r['night']):r for r in json.load(open('results.json'))}; N=nights(); out=[]
def pred(obj,nt,jd):
    es=sorted(N[(obj,nt)],key=lambda e:e['jd_mid_utc']); t=np.array([e['jd_mid_utc'] for e in es]); ra=np.array([e['ra'] for e in es]); de=np.array([e['dec'] for e in es])
    if len(set(t))<2: return ra[0],de[0],0.0
    pr=np.polyfit(t-t[0],ra,1); pd=np.polyfit(t-t[0],de,1)
    return np.polyval(pr,jd-t[0]),np.polyval(pd,jd-t[0]),float(max(abs(jd-t).min(),0))
for obj in ('s17','p4'):
    for x in json.load(open(f'../{obj}_ps1_night_positions.json')):
        nt=x['image'].split('-')[2]; r=R[(obj,nt)]; m=r.get('measure',{})
        pra,pde,_=pred(obj,nt,x['jd_mid']); c=np.cos(np.radians(pde))
        tE=(x['ra']-pra)*c*3600; tN=(x['dec']-pde)*3600
        row=dict(object=obj,night=nt,their_n_images=len(x['images']),their_images=x['images'],their_snr=round(x['snr'],2),their_use=x['use'],their_dE_file=round(x['dE'],3),their_dN_file=round(x['dN'],3),
                 their_dE_recomputed=round(float(tE),3),their_dN_recomputed=round(float(tN),3),their_sig=[round(v,3) for v in x['sig']],their_width=round(x['width'],2),their_control_pass=x['control_pass'],
                 my_verdict=r['verdict'],my_reason=r['reason'],my_max_sn_in_ellipse=r.get('max_sn_in_ellipse'),my_n_used=r.get('n_used'))
        if m and 'ra' in m:
            mra,mde,_=pred(obj,nt,m['jd_mid_utc']); mE=(m['ra']-mra)*np.cos(np.radians(mde))*3600; mN=(m['dec']-mde)*3600
            dE=tE-mE; dN=tN-mN; sE=np.hypot(x['sig'][0],m.get('err_E') or 0.2); sN=np.hypot(x['sig'][1],m.get('err_N') or 0.2)
            row.update(my_snr=m['sn'],my_dE=round(float(mE),3),my_dN=round(float(mN),3),my_err=[m.get('err_E'),m.get('err_N')],diff_E=round(float(dE),3),diff_N=round(float(dN),3),
                       diff_E_sigma=round(float(dE/sE),2),diff_N_sigma=round(float(dN/sN),2),my_tie=[m.get('tie_dE'),m.get('tie_dN')],
                       diff_if_I_skip_tie=[round(float(dE-m['tie_dE']),3),round(float(dN-m['tie_dN']),3)])
        out.append(row)
        print(obj,nt,'theirs: n%d snr %.1f use %s dE %+.2f dN %+.2f (file %+.2f %+.2f)'%(len(x['images']),x['snr'],x['use'],tE,tN,x['dE'],x['dN']),'| mine: %-11s'%r['verdict'],
              ('snr %.1f dE %+.2f dN %+.2f | diff %+.2f %+.2f = %+.1f %+.1f sigma | without my tie %+.2f %+.2f'%(row['my_snr'],row['my_dE'],row['my_dN'],row['diff_E'],row['diff_N'],row['diff_E_sigma'],row['diff_N_sigma'],*row['diff_if_I_skip_tie'])) if 'my_dE' in row else 'max SN in ellipse %s'%r.get('max_sn_in_ellipse'))
json.dump(out,open(WORK+'compare.json','w'),indent=1)
d=np.array([[o['diff_E'],o['diff_N'],o['diff_E_sigma'],o['diff_N_sigma']]+o['diff_if_I_skip_tie'] for o in out if 'diff_E' in o])
print('n',len(d),'mean diff E %.3f N %.3f ; rms %.3f %.3f ; rms in sigma %.2f %.2f ; mean diff without my tie %.3f %.3f rms %.3f %.3f'%(d[:,0].mean(),d[:,1].mean(),d[:,0].std(),d[:,1].std(),np.sqrt((d[:,2]**2).mean()),np.sqrt((d[:,3]**2).mean()),d[:,4].mean(),d[:,5].mean(),d[:,4].std(),d[:,5].std()))

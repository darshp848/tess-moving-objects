"""Edge correction for the two S13 images, from Gaia stars near the same (high-x) edge on all downloaded chips."""
import json,numpy as np
from scipy.optimize import least_squares
S='./second/'
E=json.load(open(S+'A19_edgecal.json')); r=np.array([v for c in E for v in E[c]])
r=r[(r[:,0]>2008)&(r[:,0]<2037.5)]; s=np.hypot(r[:,4],.03); g=lambda p,x:p[0]*np.exp((x-2034)/p[1])
q=least_squares(lambda p:(g(p,r[:,0])-r[:,3])/s,[.3,6],loss='soft_l1'); cov=np.linalg.inv(q.jac.T@q.jac)
k=r[:,0]>2028; res=r[k,3]-g(q.x,r[k,0]); print('chips',len(E),'stars',len(r),'near',k.sum(),'par',q.x,'near scatter',res.std(),np.c_[r[k,0],r[k,2],r[k,3],res].round(3))
sc=float(np.sqrt((res**2).sum()/(k.sum()-2))); sr=float(np.sqrt((r[k,2]**2).mean()))
d=json.load(open(S+'A19.json'))
for p in d['positions']:
    if '-S13' in p['chip']:
        e=p['err_parts']
        if 'dec_deg_no_edge_correction' not in p: p['dec_deg_no_edge_correction']=p['dec_deg']; p['rms0']=[p['rms_ra'],p['rms_dec']]
        J=np.array([(g(q.x+dp,p['x'])-g(q.x,p['x']))/1e-4 for dp in np.eye(2)*1e-4]); fe=float(np.sqrt(J@cov@J)); sl=abs(float(g(q.x,p['x'])/q.x[1]))
        c=float(g(q.x,p['x'])); cs=sl*p['cen_err_px'][0]   # correction moves with the measured x; adds to the centroid error in the same sense
        p['dec_deg']=round(p['dec_deg_no_edge_correction']-c/3600,7); e['edge_correction']=[round(sr,4),round(float(np.hypot(sc,fe)),4)]; 
        cd=e['centroid'][1]+cs; e['centroid_dec_through_edge_curve']=round(cd,4)
        p['rms_ra']=round(float(np.hypot(p['rms0'][0],sr)),4); p['rms_dec']=round(float(np.sqrt(p['rms0'][1]**2-e['centroid'][1]**2+cd**2+sc**2+fe**2)),4)
        p['edge_correction_dec_arcsec']=round(-c,4)
        p['note']=f'On the masked edge columns (code 1, x>=2032). Columns levelled and rescaled by sky ratio. Edge distortion corrected in Dec by {-c:.3f} arcsec from {int(k.sum())} Gaia star measurements at x 2028-2037.5 on {len(E)} chips (none of them on S13 itself). Treat Dec as weaker than the other nights.'
        print(p['chip'],p['ra_deg'],p['dec_deg'],p['rms_ra'],p['rms_dec'],p['note'],e)
    elif '729420' in p['chip'] or '928666' in p['chip']: p['note']='g band: star residuals in RA depend on colour (about 0.015 arcsec for a colour near BP-RP 0.95, see checks); not applied.'
json.dump(d,open(S+'A19.json','w'),indent=1)

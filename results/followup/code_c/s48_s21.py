"""Does any Sector 21 cam 1 CCD 1 forward peak (already searched field, February 2020) link with the S48 track? link.py rules, errors of from_peak.py."""
import s48_orb as orb,json,numpy as np; from s48_orb import link,Small,convert; from search.load import get_wcs
C=np.load(orb.W+'cloud.npy')[:1500]; d='/home/user/work/lead/data/small/s0021_1_1'
for m in ('slow','fast'):
    F=Small(d,m); t=F.tref+2457000; s=orb.sky(C,[(t,orb.ephem.tess([t])[0])])[0]; x,y=F.w.all_world2pix(s[0],s[1],0); on=(x>0)&(x<2048)&(y>0)&(y<2048); print(m,'share of orbits on S21 1-1 %.2f'%on.mean(),'x',np.percentile(x[on],[1,50,99]).round(0),'y',np.percentile(y[on],[1,50,99]).round(0))
    P=json.load(open(d+f'/peaks_{m}_fwd.json')); H=[h for q in P.values() for h in q['hits']]; print('  peaks',len(H),'z range',min(h['z'] for h in H),max(h['z'] for h in H))
    for z0 in (6.5,5.5):
        K=[h for h in H if h['z']>=z0 and (h['z']<6.5 or z0==6.5) and x[on].min()-30<h['x']<x[on].max()+30 and y[on].min()-30<h['y']<y[on].max()+30]; n=0
        for h in K:
            try: f=link.fit([convert(F,h),orb.trk])
            except Exception as e: continue
            v=link.verdict(f)
            if v=='LINK': n+=1; print('  LINK z %.2f x %.1f y %.1f'%(h['z'],h['x'],h['y']),{k:round(f[k],3) for k in ('chi2','prob','r','a','e','i')})
        print('  z from',z0,'peaks in the region',len(K),'links',n)

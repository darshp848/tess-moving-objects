"""apply the rules, errors, orbit, leave-one-night-out, json"""
import json,numpy as np,measure as M,orbit as O,glob,re
from astropy.time import Time
o={n:json.load(open(f'out/{n}.json')) for n,*_ in M.P0}; nb=json.load(open('out/neigh.js')); bl=json.load(open('out/blend.js')); OT={}
for f in glob.glob('out/oth_*.json'):
    for v in json.load(open(f)):
        if not v.get('off') and v.get('exp'): OT.setdefault(v['night'],[]).append((v['image'],v['oband'],round(v['sn1'],1),round(v['exp'],1)))
for n,p in o.items():
    p['stn']='T14' if n[:4]=='cfht' else 'W84'; e=[]
    for k in (0,1):
        dcr=(abs(p['color_slope'][k])*M.COLE if p['stn']=='T14' else (abs(p['dcr_shift'][k])/2 if p['band'] in 'gr' and p['airmass']>1.2 else 0.)); ed=0.
        if p['edge']<30: a,b=p['boxes']['8'],p['boxes']['14']; ed=abs(a[k]-b[k])/2
        e.append(dict(centroid=p['cen'][k],tie=p['tie_err'][k],refraction=dcr,edge=ed,floor=.02))
    if p['stn']=='T14':
        for k in (0,1): e[k]['tie']=max(e[k]['tie'],abs(p['cfht_cubic_minus_quad'][k])); p['e']=None
    p['err_parts']=e; p['e']=[float(np.sqrt(sum(v*v for v in q.values()))) for q in e]
    x=[]
    if p['sn']<5: x.append('S/N')
    if not .7<=p['width']<=1.4: x.append('width')
    if p['axis']>=1.6 and p['plant_axis_frac']<=.05: x.append('rule 2: axis ratio %.2f, and only 4.4 +- 0.5 percent of 1500 planted stars of the same brightness are as elongated (limit 5)'%p['axis'])
    if '161002' in n: x.append('rule 4: a faint fixed source at 0.8 to 0.9 arcsec, in the Legacy DR10 catalog r 24.2, g 24.7. Its flux in images of other nights is %s of the object (limit 0.100), and it pulls the place by a few hundredths of an arcsec'%{'r':'0.090 +- 0.022','i':'0.106 +- 0.041','g':'0.120 +- 0.025'}[p['band']])
    if p['edge']<10: x.append('edge')
    if p['resid_sigma']>5: x.append('pixel')
    if any(k in ('1','2','3','4','5','8') for k in p['dq']['r4']): x.append('flag')
    if p['tie_n']<15: x.append('stars')
    ot=sorted(OT.get(M.night(n),[])); p['oth']=ot; good=[t for t in ot if t[3]>=5 and (p['band']=='gri' or t[1] in dict(g='gr',r='rgi',i='irz',z='zi')[p['band']])]; p['nights_ok']=len({t[0][4:10] for t in good if t[2]<3.5}); p['worst']=max([t[2] for t in good],default=None)
    if p['nights_ok']<2 or (p['worst'] or 0)>=3.5: x.append(('rule 3: only one other night in g or r shows this place deep enough (11 September 2018, S/N at most %s). The i images of three other nights are empty too, but i is not a neighboring band of g'%p['worst']) if p['nights_ok']<2 else 'rule 3: S/N %s within 1 arcsec on another night (7 September 2018, g), limit 3.5'%p['worst'])
    p['why']=x
keep=[n for n in o if not o[n]['why']]; row=lambda n:(o[n]['mjd'],o[n]['ra'],o[n]['dec'],o[n]['e'][0],o[n]['e'][1],o[n]['stn'])
if __name__=='__main__':
    F=O.fit([row(n) for n in keep]); r,dx,dy=F.res(F.X); dx,dy=-dx[0],-dy[0]; dof=2*len(keep)-6; P=O.C2.sf(F.chi2,dof); E,S=O.el(F)
    print('keep',len(keep),'nights',len({M.night(n) for n in keep}),'chi2 %.2f dof %d p %.3f rms %.4f %.4f'%(F.chi2,dof,P,np.sqrt((dx**2).mean()),np.sqrt((dy**2).mean()))); print({k:(round(float(E[k]),5),float('%.2g'%S[k])) for k in E}); print('state',F.X.tolist())
    q=O.miss(F,[row(n) for n in o])
    for i,n in enumerate(o): p=o[n]; p['res']=[float(q['dra'][i]),float(q['ddec'][i])]; print(n,p['band'],'%.7f %.7f'%(p['ra'],p['dec']),'e %.3f %.3f'%tuple(p['e']),'O-C %.3f %.3f'%tuple(p['res']),'sn %.1f'%p['sn'],p['mag'] and '%.2f+-%.2f'%(p['mag'],p['mag_err']),p['zp'] and p['zp'][2],'oth',p['nights_ok'],p['worst'],p['why'])
    LO={}
    for nt in dict.fromkeys(M.night(n) for n in o):
        a=[row(n) for n in keep if M.night(n)!=nt]; b=[row(n) for n in o if M.night(n)==nt and (n in keep)] or [row(n) for n in o if M.night(n)==nt]
        G=O.fit(a,F.X.copy()); m=O.miss(G,b); LO[nt]=dict(mean_ra=m['mean'][0],mean_dec=m['mean'][1],sig_ra=m['sig'][0],sig_dec=m['sig'][1],equiv_sigma=m['equiv_sigma'],kept=any(M.night(n)==nt for n in keep)); print('leave out',nt,{k:round(float(v),3) for k,v in LO[nt].items()})
    A=O.fit([row(n) for n in o],F.X.copy()); print('all 23: chi2 %.1f dof %d'%(A.chi2,2*len(o)-6)); D=O.fit([row(n) for n in keep if o[n]['stn']=='W84'],F.X.copy()); print('DECam only chi2 %.1f n %d'%(D.chi2,sum(o[n]['stn']=='W84' for n in keep))); m=O.miss(D,[row(n) for n in o if o[n]['stn']=='T14']); print('CFHT from DECam only',m['mean'],m['sig'],m['equiv_sigma'])
    json.dump(dict(o=o,keep=keep,X=F.X.tolist(),cov=F.cov.tolist(),E={k:float(v) for k,v in E.items()},S=S,chi2=float(F.chi2),dof=dof,P=float(P),LO=LO,rms=[float(np.sqrt((dx**2).mean())),float(np.sqrt((dy**2).mean()))],all23=float(A.chi2),decam=dict(chi2=float(D.chi2),X=D.X.tolist()),cfht_from_decam={k:m[k] for k in('mean','sig','equiv_sigma')}),open('out/build.js','w'),default=float)

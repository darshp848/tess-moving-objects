"""Rules, orbit, TESS comparison, files. finish.py lock = apply R1-R7, write places.json and code1_locked.json. finish.py orbit = the fits. finish.py out = json and psv."""
import sys; from orbit import *
from datetime import datetime,timezone
RT='/home/user/tess-moving-objects/mpc/'; now=lambda:datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def lock():
    C=[c['image'] for c in json.load(open(ft.D+'../claimed.json'))['A24']]; B=json.load(open(W+'blend.json')); good=[];bad=[]
    for t in C:
        o=json.load(open(W+f'res/{t}.json')); y=[]
        if 'ra' not in o: bad.append(dict(image=t,filt=o['filt'],reason=o.get('fail'))); continue
        if o['sn']<5: y.append('R1: S/N %.1f'%o['sn'])
        if not .7<=o['width']<=1.5: y.append('R2: width %.2f of the stars (1 sigma %.2f to %.2f)'%(o['width'],*o['width_1s']))
        if o['chi2']>=2: y.append('R2: chi-square %.1f'%o['chi2'])
        q=[u for u in o['others'] if 'sn' in u and u['bad']==0]; hot=[u for u in q if u['sn']>=3.5]; deep=[u for u in q if u['sn']<3.5 and u['sn_if_fixed']>=5]
        if hot: y.append('R3: '+', '.join('%s %s S/N %.1f'%(u['name'],u['filt'],u['sn']) for u in hot)+' at the same sky place on another night')
        if len(deep)<2: y.append('R3: only %d other nights deep enough'%len(deep))
        mb=o['mag_rough']; nb=[n for n in B[t].get('near',[]) if n['d']<2 and (n.get(o['filt']) or 99)<mb+2.5]
        if nb: y.append('R4: catalog source '+', '.join('%.2f arcsec away, %s %.1f'%(n['d'],o['filt'],n[o['filt']]) for n in nb))
        if o['edge']<20: y.append('R5: edge')
        if o['flag_px']: y.append('R5: %d flagged pixels within one stellar width'%o['flag_px'])
        if o['n_gaia']<15 or max(o['star_rms'])>=.05: y.append('R6')
        if max(map(abs,o['time_check_ms']))>100: y.append('R7')
        o['n_empty_nights']=len(deep); (bad if y else good).append({**o,'reason':'; '.join(y)} if y else o); print(t,o['filt'],'%.1f'%o['sn'],y or 'PASS',flush=True)
    good.sort(key=lambda o:o['mid']); json.dump(dict(positions=good,failed=bad),open(W+'places.json','w'),indent=1)
    json.dump(dict(written_utc=now(),positions=[dict(image=o['image'],utc_mid=o['utc_mid'],ra=o['ra'],dec=o['dec'],rms=o['rms'],sn=o['sn']) for o in good],failed=[dict(image=o['image'],ra=o.get('ra'),dec=o.get('dec'),reason=o['reason']) for o in bad]),open(W+'code1_locked.json','w'),indent=1); print(len(good),'pass on',len({int(o['mid']-.7) for o in good}),'nights;',len(bad),'fail; locked',now())
def orb():
    D=json.load(open(W+'places.json')); G=D['positions']; a=lambda k:np.array([o[k] for o in G]); mj,ra,de,rm=a('mid'),a('ra'),a('dec'),a('rms'); jd,OB=setup(mj); x0=np.array([10.900832021876722,-8.246837383123637,-12.34660986858516,.0025892953086810587,.0022178782743434737,.0026754120204483017])
    x,C,r,c2=fit(x0,jd,OB,ra,de,rm[:,0],rm[:,1]); n=len(G); rs=np.c_[r[:n]*rm[:,0],r[n:]*rm[:,1]]; E=el(x); Ee=elerr(x,C); rms=float(np.sqrt(np.mean(rs**2))); print('n',n,'chi2 %.1f for %d rms %.3f'%(c2,2*n-6,rms)); print({k:(round(E[k],6),round(Ee[k],6)) for k in E}); P=pred(x,jd,OB)
    for o,q,z,p in zip(G,rs,np.c_[r[:n],r[n:]],P): o['res']=q.tolist(); print(o['image'],o['filt'],'res %+.3f %+.3f (%+.1f %+.1f sig) delta %.2f r %.2f'%(*q,*z,p[2],p[3]))
    nt=np.floor(mj-.7); L=[]
    for k in sorted(set(nt)):
        u=nt!=k; y,_,_,_=fit(x,jd[u],OB[u],ra[u],de[u],rm[u,0],rm[u,1]); p=pred(y,jd[~u],OB[~u]); d=np.c_[(ra[~u]-p[:,0])*np.cos(np.radians(de[~u]))*3600,(de[~u]-p[:,1])*3600]; m=d.mean(0); L.append(dict(night=Time(k+1.0,format='mjd').strftime('%Y-%m-%d'),n=int((~u).sum()),dE=float(m[0]),dN=float(m[1]))); print('left out',L[-1],flush=True)
    fl=[]
    F=[o for o in D['failed'] if o.get('ra')]; j2,O2=setup([o['mid'] for o in F]); p=pred(x,j2,O2)
    for o,q in zip(F,p): o['minus_orbit']=[(o['ra']-q[0])*np.cos(np.radians(q[1]))*3600,(o['dec']-q[1])*3600]; print('failed',o['image'],o['filt'],'S/N %.1f'%o['sn'],np.round(o['minus_orbit'],2),o['reason'])
    out=dict(state=x.tolist(),cov=C.tolist(),epoch=T0,chi2=c2,n=n,rms=rms,el=E,err=Ee,leave=L,delta=P[:,2].tolist(),r=P[:,3].tolist()); json.dump(out,open(W+'orbit.json','w'),indent=1); json.dump(D,open(W+'places_res.json','w'),indent=1)
if __name__=='__main__': dict(lock=lock,orbit=orb)[sys.argv[1]]()

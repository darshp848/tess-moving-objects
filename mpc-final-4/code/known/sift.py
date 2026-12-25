import glob,json,csv,numpy as np,core,ours
D=core.DL; o=json.load(open(D/'o.json'))['A35']; X=np.array(o['state'])
def pl(jd,stn='500'):
    ob=core.ground(jd,stn); d=core.look(X,o['epoch'],core.utc2tdb(jd),ob,core.P,core.MASS); return d/np.linalg.norm(d,axis=1)[:,None]
res={}
for tag in ('s2611.14330','s2611.38833'):
    R=[]; files=glob.glob(str(D/'web'/tag/'**/*.psv'),recursive=True); bad=0
    for f in files:
        h=None
        for l in open(f,errors='replace'):
            if l[0] in '#!' or not l.strip(): continue
            q=[x.strip() for x in l.rstrip('\n').split('|')]
            if 'obsTime' in q: h=q; continue
            r=dict(zip(h,q))
            try: R.append((ours.iso(r['obsTime']),float(r['ra']),float(r['dec']),r.get('provID') or r.get('trkSub') or r.get('permID') or q[0]or q[1],r['obsTime']))
            except Exception: bad+=1
    jd=np.array([r[0] for r in R]); d=pl(jd,'W84'); u=core.unit(np.array([r[1] for r in R]),np.array([r[2] for r in R])); s=np.linalg.norm(d-u,axis=1)*core.AS; k=np.argsort(s)[:4]
    # control: plant 20 rows on the path
    print(tag,len(files),'files',len(R),'rows',len({r[3] for r in R}),'names bad',bad,'range',min(r[4] for r in R),max(r[4] for r in R)); [print('  ',R[i][3:],round(s[i],1)) for i in k]
    rng=np.random.default_rng(3); pk=rng.choice(len(R),20,replace=False); u2=u.copy(); u2[pk]=d[pk]+rng.normal(0,.3/core.AS,(20,3)); s2=np.linalg.norm(d-u2,axis=1)*core.AS; print('  planted found within 30":',int((s2[pk]<30).sum()),'of 20; others',int((s2<30).sum())-int((s2[pk]<30).sum()))
    res[tag]=dict(files=len(files),rows=len(R),names=len({r[3] for r in R}),unread_rows=bad,nearest_arcsec=float(s.min()),nearest=R[k[0]][3],within_30=int((s<30).sum()),planted='%d of 20'%int((s2[pk]<30).sum()))
# VE39 improved
exec(open(D.parent/'code/near.py').read().split('# 2025 VE39')[1].split('d,g,_=place')[0])
A=[r for r in csv.reader(open(D/'web/s2611.38833/anc/archival_positions.csv')) if r and r[0]=='2025 VE39']; print(A)
j2=np.array([ours.iso(r[2]) for r in A]); u2=core.unit(np.array([float(r[3]) for r in A]),np.array([float(r[4]) for r in A])); print('A35 minus archival VE39, deg',np.degrees(np.linalg.norm(pl(j2,'W84')-u2,axis=1)).round(2))
jj=np.array([r[0] for r in R]); u=core.unit(np.array([r[1] for r in R]),np.array([r[2] for r in R])); T=core.Set(core.utc2tdb(np.r_[jj,j2]),np.r_[core.ground(jj,'X05'),core.ground(j2,'W84')],np.r_[u,u2],np.full(len(jj)+len(j2),.12)); fr,p,c,ok,_=ours.solve(T); e=core.off(p,T,fr); el=core.elements(core.tostate(p,fr.F,fr.o0),fr.t0); print(ok,abs(e).max(),el)
t=np.array([ours.iso(q['utc_mid']) for q in json.load(open(D/'pos.json'))['A35']['positions']]); ob=core.ground(t,'W84'); d=core.look(core.tostate(p,fr.F,fr.o0),fr.t0,core.utc2tdb(t),ob,core.P,core.MASS); d/=np.linalg.norm(d,axis=1)[:,None]; sp=np.degrees(np.linalg.norm(d-pl(t,'W84'),axis=1)); print('sep of improved VE39 at our nights deg',sp.round(2))
res['ve39']=dict(archival_sep_deg=np.degrees(np.linalg.norm(pl(j2,'W84')-u2,axis=1)).round(3).tolist(),fit_max_arcsec=float(abs(e).max()),el={k:float(v) for k,v in el.items()},sep_at_our_nights_deg=sp.round(3).tolist())
json.dump(res,open(D/'sift.json','w'),indent=1)

import sys,json,gzip,numpy as np,core,ours
D=core.DL; o=json.load(open(D/'o.json'))['A35']; X=np.array(o['state']); V=np.array(o['cov']); p=np.array(o['p']); F=np.array(o['F']); o0=np.array(o['o0'])
def place(jd,stn):
    jd=np.atleast_1d(jd); ob=core.ground(jd,stn); d=core.look(X,o['epoch'],core.utc2tdb(jd),ob,core.P,core.MASS); g=np.linalg.norm(d,axis=1); d=d/g[:,None]; return d,g,ob
rd=lambda d:(np.degrees(np.arctan2(d[:,1],d[:,0]))%360,np.degrees(np.arcsin(d[:,2])))
out={}
# motion at the nights
A=json.load(open(D/'pos.json'))['A35']['positions']; M=[]
for q in A:
    j=ours.iso(q['utc_mid']); d,g,_=place(np.array([j-1/24,j,j+1/24]),q['stn']); f=core.frame(d[1]); v=(d[2]-d[0])@f.T*core.AS/2; t=core.utc2tdb(j); sun=core.P[int(round(t-core.TG)),0]; ob=core.ground(np.array([j]),q['stn'])[0]; r=np.linalg.norm(ob+d[1]*g[1]-sun)
    M.append(dict(utc=q['utc_mid'],stn=q['stn'],ra=q['ra_deg'],dec=q['dec_deg'],mag=q['mag'],band=q['band'],east=round(v[0],3),north=round(v[1],3),delta=round(g[1],2),r=round(r,2),miss=round(float(np.linalg.norm(d[1]-core.unit(q['ra_deg'],q['dec_deg']))*core.AS),3))); print(M[-1])
out['nights']=M
# 2025 VE39
def p80(l):
    y,m,dd=l[15:32].split(); f=float(dd); import datetime as dt; jd=2440587.5+dt.datetime(int(y),int(m),int(f),tzinfo=dt.timezone.utc).timestamp()/86400+f%1
    a=[float(x) for x in l[32:44].split()]; s=-1 if l[44]=='-' else 1; b=[float(x) for x in l[45:56].split()]
    return jd,15*sum(x/60**i for i,x in enumerate(a)),s*sum(x/60**i for i,x in enumerate(b)),l[65:71].strip(),l[77:80]
R=[p80(l) for l in json.load(open(D/'web/ve39.json'))[0]['OBS80'].split('\n') if len(l)>70]
d,g,_=place(np.array([r[0] for r in R]),'X05'); u=core.unit(np.array([r[1] for r in R]),np.array([r[2] for r in R])); s=np.linalg.norm(d-u,axis=1)*core.AS; print('VE39 seps',s.round(1),'ra,dec ours',rd(d)[0][0],rd(d)[1][0],'dist',g[0])
f=core.frame(u[0]); print('motion VE39 arcsec/h',(u[-1]-u[0])@f.T*core.AS/(R[-1][0]-R[0][0])/24,'ours',(d[-1]-d[0])@f.T*core.AS/(R[-1][0]-R[0][0])/24)
out['ve39_sep_arcsec']=[round(float(x),1) for x in s]
# joint fit
S,_=ours.data(D/'TMOA35.psv'); jj=np.array([r[0] for r in R]); T=core.Set(core.utc2tdb(jj),core.ground(jj,'X05'),u,np.full(len(R),.15)); J=S+T; fr,pp,c,ok,_=ours.solve(J); e=core.off(pp,J,fr); print('joint',ok,c,2*len(J.t)-6,'max',abs(e).max(),core.elements(core.tostate(pp,fr.F,fr.o0),fr.t0)); out['ve39_joint']=dict(converged=bool(ok),chi2=float(c),dof=2*len(J.t)-6,max_miss_arcsec=float(abs(e).max()))
# error of our place in 2025, 2016
def par(q,jd,stn):
    x=core.tostate(q,F,o0); jd=np.atleast_1d(jd); d=core.look(x,o['epoch'],core.utc2tdb(jd),core.ground(jd,stn),core.P,core.MASS); return d/np.linalg.norm(d,axis=1)[:,None]
b=par(p,jj[:1],'X05'); G=np.stack([(par(p+np.eye(6)[k]*core.ST[k],jj[:1],'X05')-b)[0]/core.ST[k] for k in range(6)]).T; C=G@V@G.T; print('1sig 2025',np.sqrt(np.linalg.eigvalsh(C)[-1])*core.AS); out['sigma_2025_arcsec']=float(np.sqrt(np.linalg.eigvalsh(C)[-1])*core.AS)
# W84 observations of unnumbered objects 1-6 Sept 2016 
n=0; Z={}; near=[]
for l in open(D/'w84_2016.txt',encoding='latin1'):
    if not l[15:23] in('2016 09 ','2016 08 '): continue
    j,ra,de,m,st=p80(l.rstrip('\n'))
    if not 2457632.4<j<2457638: continue
    d,_,_=place(j,'W84'); s=float(np.linalg.norm(d[0]-core.unit(ra,de)))*180/np.pi; n+=1; Z.setdefault(l[5:12],[]).append((round(j,3),round(ra,3),round(de,3),m,round(s,2)))
print('W84 obs',n,'objects',len(Z)); 
for k,v in sorted(Z.items(),key=lambda x:min(q[4] for q in x[1]))[:12]: print(k,v[:3])
out['w84_unn_objects_1_5_sep2016']=len(Z); out['w84_nearest_deg']=min(min(q[4] for q in v) for v in Z.values())
json.dump(Z,open(D/'w84near.json','w')); json.dump(out,open(D/'near.json','w'),indent=1,default=float)

"""Second screen: orbits refitted with an extra 0.1 arcsec error shared by each night and station.
Kept: inside the full error ellipse (chi-square 25 for 2 numbers, plus 3 arcsec), any tracklet; then motion within 35 percent or 3 arcsec/h if it spans over 0.002 day."""
import sys,json
from collections import defaultdict,Counter
from screen import *
import screen
G_,R=sys.argv[1:3]; SHA=float(sys.argv[3]) if len(sys.argv)>3 else .1; ONLY=sys.argv[4].split(',') if len(sys.argv)>4 else None; FN=sys.argv[5] if len(sys.argv)>5 else 'wide.json'; o=json.load(open(HERE+'/ours.json')); L=[]; ep={}
for k in ONLY or o:
    ob=psv_obs(read_psv(R+('/signal3_positions.psv' if k=='A1' else '/mpc-final/TMOA%02d.psv'%int(k[1:])))); f=fit(np.array(o[k]['state']),o[k]['epoch'],ob,h=2,shared=SHA,itmax=20)
    L.append((k,f['y'],f['ep'],f['cov']))
s=Scr(L); s.sig=s.sig/3   # compare() then uses 5 sigma instead of 15, and one degree for one sigma
print({k[0]:'%.1f %.1f'%(3*x.min(),3*x.max()) for k,x in zip(L,s.sig)},flush=True)
def cov2(k,jd,st,sat):
    y,e,C=[(a,b,c) for n,a,b,c in L if n==k][0]; w,V=np.linalg.eigh(C); tt,oo,_=observer([jd],[st],np.array([sat or (np.nan,)*3],float)); sn=sun(tt); M=np.zeros((2,2)); lo,hi=min(e,tt[0])-60,max(e,tt[0])+10
    def at(y): T=Traj(y,e,lo,hi); return radec(T.tab,T.t0,T.h,tt,oo,sn)[0]
    p=at(y)
    for j in range(6):
        d=V[:,j]*np.sqrt(max(w[j],0))*.3; q=(at(y+d)-at(y-d))/.6; q[0]=q[0]*np.cos(p[1]); q*=AS; M+=np.outer(q,q)
    return p,M
for l,f in (('cmt','CmtObs'),('itf','itf'),('unn','UnnObs')): obs80(s,l,DL+'/mpc/%s.txt.gz'%f)
R=[]
for f in sorted(glob.glob(DL+'/sift/x/anc/*.psv')):
    for r in read_psv(f): R.append((r.get('trkSub') or r.get('provID') or r.get('permID'),iso(r['obsTime']),float(r['ra']),float(r['dec']),r['stn'],None))
table(s,'sift',R)
for t,a,b in (('S4','Table_S4_L2_astrometry','fmg_name'),('S5','Table_S5_linked_detections','catalogue_name')): table(s,t,[(r[b],float(r['mjd_mid_utc'])+2400000.5,float(r['ra_deg']),float(r['dec_deg']),r['station'],None) for r in csv.DictReader(open(DL+'/giorgi/%s.csv'%t.replace(t,a)))])
out=[]
for k,*_ in L:
    G=defaultdict(list); c=Counter()
    for r in s.rows.get(k,[]): G[(r[0],r[8][5:12] if r[0] in('itf','unn') else r[8][:12],r[4],int(r[1]))].append(r)
    for (l,n,st,_),q in G.items():
        q.sort(key=lambda r:r[1]); a=q[0]; p,M=cov2(k,a[1],st,a[9]); v=np.array([a[5],a[6]]); x2=float(v@np.linalg.solve(M+np.eye(2)*9,v)); c['near path '+l]+=1
        if x2>25: continue
        c['in ellipse '+l]+=1; m=None; sp=q[-1][1]-a[1]
        if sp>.002:
            tt,oo,_=observer([a[1],q[-1][1]],[st]*2,np.array([x[9] or (np.nan,)*3 for x in (a,q[-1])],float)); T=s.tab[[x[0] for x in L].index(k)]; g=radec(T,TS,H,tt,oo,sun(tt))
            w=np.array([((g[1,0]-g[0,0]+np.pi)%(2*np.pi)-np.pi)*np.cos(p[1]),g[1,1]-g[0,1]])*AS/(sp*24); jd=np.array([r[1] for r in q]); t=jd-jd.mean(); z=np.array([t@np.array([r[5] for r in q]),t@np.array([r[6] for r in q])])/(t@t)/24; m=(float(np.hypot(*w)),float(np.hypot(*z)))
        good=m is None or m[1]<=max(3,.35*m[0])
        if good: c['also motion '+l]+=1
        out.append(dict(obj=k,list=l,name=n,stn=st,jd=a[1],n=len(q),span=sp,x2=x2,sep=float(np.hypot(*v)),motion=m,good=good,line=a[8]))
    print(k,dict(c),'not testable',{b:v for (a,b),v in s.nt.items() if a==k and v},flush=True)
json.dump(out,open(HERE+'/'+FN,'w'),indent=0,default=float)
for x in sorted(out,key=lambda x:x['x2']):
    if x['good'] or (x['motion'] and x['motion'][1]<10): print(x)

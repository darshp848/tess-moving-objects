"""Known orbits that pass through the peak if moved along themselves: line of sight cut with the orbit plane, then distance and motion compared."""
from d0 import *; import gzip
GM=orbit.GM; R=[]
for l_ in gzip.open('/root/work/kd/mpc/MPCORB.DAT.gz','rt',encoding='latin1'):
    try: M,w,O,i,e,n,a=[float(l_[p:s]) for p,s in ((26,35),(37,46),(48,57),(59,68),(70,79),(80,91),(92,103))]
    except ValueError: continue
    if a>6: R.append((l_[166:194].strip(),a,e,i,O,w,M,l_[20:25],l_[105],l_[127:136].strip(),l_[8:13],'MPC'))
nM=len(R)
for x in json.load(open('/root/work/kd/supp.json')):
    if x['a'] and x['a']>6 and None not in (x['e'],x['i'],x['node'],x['peri']): R.append((x['name'],x['a'],x['e'],x['i'],x['node'],x['peri'],x.get('M') if x.get('M') is not None else np.nan,str(x.get('epoch')),'r','',str(x.get('H')),x['src']))
d=json.load(open('/root/work/kd/jpl/comets.json'))
for x in d['data']:
    x=dict(zip(d['fields'],x))
    try: e,q,i,O,w=[float(x[k]) for k in ('e','q','i','om','w')]
    except Exception: continue
    e=min(e,.99999); R.append((x['full_name'].strip(),q/(1-e),e,i,O,w,np.nan,x['tp'],'c',str(x['first_obs'])+'..'+str(x['last_obs']),str(x['M1']),'JPL comet'))
print('orbits a>6: MPC',nM,'all',len(R)); a,e,i,O,w=np.array([r[1:6] for r in R],float).T; i,O,w=map(np.radians,(i,O,w)); ce,se=np.cos(known.EPS),np.sin(known.EPS); q2=lambda v:np.stack([v[...,0],ce*v[...,1]-se*v[...,2],se*v[...,1]+ce*v[...,2]],-1)
Pv=q2(np.stack([np.cos(O)*np.cos(w)-np.sin(O)*np.sin(w)*np.cos(i),np.sin(O)*np.cos(w)+np.cos(O)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)],-1)); Qv=q2(np.stack([-np.cos(O)*np.sin(w)-np.sin(O)*np.cos(w)*np.cos(i),-np.sin(O)*np.sin(w)+np.cos(O)*np.cos(w)*np.cos(i),np.cos(w)*np.sin(i)],-1)); W=np.cross(Pv,Qv)
sec=int(sys.argv[1]) if len(sys.argv)>1 else 37
for x0 in ((1215.6,1868.8)):
    t=tr(x0); T=known.tess(37); b=np.array(t['btjd']); s=lambda t_:known.sun_state(np.atleast_1d(t_)+2457000)[0][0]; U=[known.sky2unit(t['ra'][k],t['dec'][k]).ravel() for k in (0,4,8)]; m=b[4]; ob=T(m)-s(m); u=U[1]; D=-(W@ob)/(W@u); X=ob+D[:,None]*u; r=np.linalg.norm(X,axis=1); nu=np.arctan2((X*Qv).sum(1),(X*Pv).sum(1)); ro=a*(1-e*e)/(1+e*np.cos(nu)); h=np.sqrt(GM/(a*(1-e*e))); V=h[:,None]*(-np.sin(nu)[:,None]*Pv+(e+np.cos(nu))[:,None]*Qv)
    ok0=(D>3)&(D<80); X2=ro[:,None]/np.maximum(r,1e-6)[:,None]*X   # point on the orbit in this direction
    out=[]
    for k,tt in ((0,b[0]),(2,b[8])):
        dt=tt-m; acc=-GM*X2/np.maximum(ro,1e-3)[:,None]**3; Y=X2+V*dt+acc*dt*dt/2-(T(tt)-s(tt)); Y/=np.linalg.norm(Y,axis=1)[:,None]; out.append(Y)
    y0=X2-ob; y0/=np.linalg.norm(y0,axis=1)[:,None]; mo=(out[1]-out[0]); tm=U[2]-U[0]; dm=np.linalg.norm(mo-tm,axis=1)/np.linalg.norm(tm); off=np.degrees(np.arccos(np.clip(y0@u,-1,1))); sc=np.where(ok0,np.hypot(dm/.04,(ro/np.maximum(r,1e-6)-1)/.05),99)
    print('== x',x0,'orbits whose curve passes the place with the right motion: score = distance in 5% of r and 4% of motion')
    for j in np.argsort(sc)[:14]: print('  score %.2f'%sc[j],R[j][0],'a %.1f e %.2f i %.1f node %.1f'%R[j][1:5],'r on orbit %.1f, needed %.1f'%(ro[j],r[j]),'motion diff %.3f'%dm[j],'U',R[j][8],'arc',R[j][9],'H',R[j][10],R[j][11])
    print('  number with score<1:',(sc<1).sum())

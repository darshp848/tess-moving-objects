from orb import *; import gzip
f=np.load('j21.npy')[:100]; g=np.arange(-3000,3040,5.); O=orbits(f,J0-3010,J0+3050); M=[];E_=[]
for d in g:
    j=J0+d; q=np.array(known.unit2sky(O.seen(j,earth(j))[0])); r0=np.median(q[0]);d0=np.median(q[1]); M.append((r0,d0)); E_.append(max(np.std((q[0]-r0)*np.cos(np.radians(d0))),np.std(q[1]-d0))*3600)
M=np.array(M);E_=np.array(E_); u=known.sky2unit(*M.T).T; n=0;c=0;hit=[]
for l in gzip.open('../mpc/itf.txt.gz','rt',errors='replace'):
    if len(l)<56: continue
    try: y,mo,dy=int(l[15:19]),int(l[20:22]),float(l[23:32]); ra=(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600)*15; de=(int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600)*(-1 if l[44]=='-' else 1)
    except ValueError: continue
    n+=1
    a=(14-mo)//12; Y=y+4800-a; m=mo+12*a-3; jd=int(dy)+(153*m+2)//5+365*Y+Y//4-Y//100+Y//400-32045-.5+dy%1; d=jd-J0
    if not g[0]<d<g[-1]: continue
    k=int((d-g[0])/5); w=(d-g[k])/5; p=u[k]*(1-w)+u[k+1]*w; p/=np.linalg.norm(p); x=known.sky2unit(np.array([ra]),np.array([de]))[:,0]; s=np.degrees(np.arccos(min(1,p@x)))*3600; tol=60+3*E_[k]
    if s<600: c+=1
    if s<tol: hit.append((round(d,1),l[:80].strip(),round(s),round(E_[k])))
print('observations',n,'within 10 arcmin',c,'within 60 arcsec + 3 sigma',len(hit)); [print(*h) for h in hit[:30]]

import sys,pickle,json,gzip,re,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'j3.pkl','rb')); el=P['el']
for k in el: print(k,np.percentile(el[k],[2.5,50,97.5]).round(3))
T0=2457000+P['t0']; ob=known.tess(23)(P['t0']); X=P['bary'].mean(0)[:3]; u=X-ob; u/=np.linalg.norm(u)
med={k:np.median(el[k]) for k in el}
# every orbit in MPCORB (no magnitude cut) with aphelion beyond 4.5 au, two-body move to the peak time
rows=[]
with gzip.open(known.CACHE/'MPCORB.DAT.gz','rt',encoding='latin1') as f:
    for l in f:
        if l.startswith('-----'): break
    for l in f:
        if len(l)<160: continue
        try: M,w,O,i,e,a=[float(l[p:q]) for p,q in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]
        except ValueError: continue
        if a*(1+e)<30: continue
        y={'I':18,'J':19,'K':20}[l[20]]; D='0123456789ABCDEFGHIJKLMNOPQRSTUV'
        jd=(np.datetime64(f'{y}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}')-np.datetime64('2000-01-01')).astype(int)+2451544.5
        rows.append((a*(1-e),e,M,i,O,w,jd,l[166:194].strip() or l[:7],l[8:13],l[105],l[127:136],'mp'))
n=len(rows)
for r in json.load(open(known.CACHE/'comets.json'))['data']:
    F=lambda x: float(x) if x not in (None,'') else np.nan
    q,e,i,O,w,tp=[F(r[j]) for j in (4,3,5,6,7,8)]; ep=F(r[2])
    if not np.isfinite([q,e,tp]).all(): continue
    a=q/max(abs(1-e),1e-9); nn=np.sqrt(known.GMS/a**3)/np.pi*180
    rows.append((q,e,nn*(ep-tp),i,O,w,ep,r[0].strip(),r[9] or '','','','com'))
print('orbits: minor planets with Q>4.5',n,'comets',len(rows)-n)
A=np.array([r[:7] for r in rows]).T; q,e,M,i,O,w,ep=A; a=q/np.abs(1-e)
M2=np.deg2rad(M)+np.sqrt(known.GMS/np.maximum(a,1e-9)**3)*(T0-ep)
p,v=known.kepler_state(q,e,M2,np.deg2rad(i),np.deg2rad(O),np.deg2rad(w)); s,sv=[z[0] for z in known.sun_state(T0)]
D=p+s[:,None]-ob[:,None]; d=np.linalg.norm(D,axis=0); U=D/d; sep=np.rad2deg(np.arccos(np.clip(u@U,-1,1)))
dv=v+sv[:,None]-known.tess(23)(P['t0'],1)[:,None]; mu=np.linalg.norm(dv-(dv*U).sum(0)*U,axis=0)/d*206265/21
r=np.linalg.norm(p,axis=0)
print('-- within 2 deg now (two-body), 5<rate<30');
for j in np.argsort(sep):
    if sep[j]>4: break
    if 1.5<mu[j]<6: print(rows[j][7:],'sep',round(sep[j],2),'rate',round(mu[j],1),'r',round(r[j],2),'aei',a[j].round(2),e[j].round(3),i[j].round(1))
print('-- similar elements (a 10-16, e .4-.65, i 16-20)')
for j in np.where((q>28)&(q<50)&(((i>26.8)&(i<29.5))|(i>150)&(i<153))&(sep<20))[0]: print(rows[j][7:],a[j].round(2),e[j].round(3),i[j].round(2),'node',O[j],'peri',w[j],'sep',round(sep[j],1),'r',r[j].round(1))
# any position on the orbit: distance of the peak's (heliocentric) place from each orbit
Xh=P['helio'].mean(0)[:3]; eps=known.EPS; R=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]]); xe=R@Xh; Vh=R@P['helio'].mean(0)[3:]
i_,O_,w_=np.deg2rad([i,O,w]); nrm=np.array([np.sin(i_)*np.sin(O_),-np.sin(i_)*np.cos(O_),np.cos(i_)]); off=np.rad2deg(np.arcsin(xe@nrm/np.linalg.norm(xe)))
hh=np.cross(xe,Vh); hh/=np.linalg.norm(hh); pl=np.rad2deg(np.arccos(np.clip(hh@nrm,-1,1)))
nod=np.array([np.cos(O_),np.sin(O_),0*O_]); m=np.cross(nrm.T,nod.T).T; th=np.arctan2(xe@m,xe@nod); rr=q*(1+e)/(1+e*np.cos(th-w_))
print('-- orbit plane within 4 deg and |dr|<1.2 au at that longitude'); 
for j in np.where((pl<4)&(np.abs(rr-np.linalg.norm(xe))<9)&(sep<20))[0]: print(rows[j][7:],'plane',pl[j].round(2),'r there',rr[j].round(2),'aei',a[j].round(2),e[j].round(3),i[j].round(2),'sep now',sep[j].round(1))

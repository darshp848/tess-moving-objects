import sys,json,re; sys.path[:0]=['/home/user/tess-moving-objects/tools/d','/home/user/tess-moving-objects']
from known import *; from kernels import _drift_all, elements_to_state, K2
from search import known as LK
K=Known('/home/user/data'); B,lim,H,rec=K.supp
def path(st0,tr0,sec,c,d,t):
    st=np.array([st0]); _drift_all(st,np.array([t-tr0])); jd=t+2457000; o=observe(st,0.,K.sun(jd),K.obs(jd))[0]
    # light time handled in observe about state epoch t
    ra,dec=radec(o[:3]); w=LK.wcs_of(LK.field(sec,c,d)); x,y=LK.sky2pix(w,np.array([ra]),np.array([dec])); return x[0],y[0],o[4],o[3],ra,dec
name=sys.argv[1]; i=[n for n,r in enumerate(rec) if r['name']==name][0]; y,ep=B[i]; e=rec[i]
P=2*np.pi*e['a']**1.5/np.sqrt(K2); t0,x0,y0=1339.6,950.2,1504.3
t0=float(sys.argv[2]); x0=float(sys.argv[3]); y0=float(sys.argv[4]); s1=list(map(int,sys.argv[5].split(','))); t2=float(sys.argv[6]); x2=float(sys.argv[7]); y2=float(sys.argv[8]); s2=list(map(int,sys.argv[9].split(',')))
w=LK.wcs_of(LK.field(*s1)); ra,dec=LK.unit2sky(LK.sky2unit(*w.all_pix2world([[x0,y0]],0)[0])) if False else w.all_pix2world([[x0,y0]],0)[0]; u=vec(ra,dec)
best=None
S=np.repeat(y[None],20001,0); dt=np.linspace(-P/2,P/2,20001); _drift_all(S,dt); jd=t0+2457000; o=observe(S,0.,K.sun(jd),K.obs(jd)); j=ang(o[:,:3],u).argmin()
S=np.repeat(y[None],20001,0); dt=dt[j]+np.linspace(-P/20000,P/20000,20001); _drift_all(S,dt); o=observe(S,0.,K.sun(jd),K.obs(jd)); d=ang(o[:,:3],u); j=d.argmin(); st=S[j]
print(name,e['a'],e['e'],e['i'],'H',e['H'],'| first place: off px',d[j]*3600/21,'r',o[j,4],'V',e['H']+5*np.log10(o[j,3]*o[j,4]),'dt days along orbit',dt[j],'of',P)
for t in (t0-10,t0,t0+10): print('  first',[round(float(v),2) for v in path(st,t0,*s1,t)])
for t in (t2-10,t2,t2+10): print('  second',[round(float(v),2) for v in path(st,t0,*s2,t)])
print('  measured second',t2,x2,y2)

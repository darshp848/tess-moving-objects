"""DR10 DECam exposures of July to December 2018 that hold parts of the region of the S1 track ALONE (no link). No pixels."""
import re,json; from orb import *; import dec; from concurrent.futures import ThreadPoolExecutor
X=np.load(D+'out/cloud1.npz')['X']; out={}
def night(mj):
    a,d=sky(X,[mj]); a,d=a[:,0],d[:,0]; r0,d0=np.median(a),np.median(d); cd=np.cos(np.radians(d0)); x=(a-r0)*cd*3600; y=(d-d0)*3600; cv=np.cov(x,y)*2.25+np.eye(2); return r0,d0,cv
G=[]
for mj in np.arange(58400,58470,3.):      # DES season
    r0,d0,cv=night(mj); w,v=np.linalg.eigh(cv); s=2.4477*np.sqrt(w)
    for f in np.linspace(-1,1,max(2,int(2*s[1]/400)+2)):
        for g in np.linspace(-1,1,max(2,int(2*s[0]/400)+1)):
            if f*f+g*g<1.3: e,n=v@np.array([g*s[0],f*s[1]]); G.append((mj,r0+e/3600/np.cos(np.radians(d0)),d0+n/3600))
print(len(G),'places')
def one(g):
    L=dec.exps(g[1],g[2]); return g[0],[(c,e) for c,e in L if e.startswith('c4d_18')]
with ThreadPoolExecutor(3) as ex:
    for mj,L in ex.map(one,G):
        for c,e in L:
            m=Time(f'20{e[4:6]}-{e[6:8]}-{e[8:10]}T{e[11:13]}:{e[13:15]}:{e[15:17]}').mjd
            if abs(m-mj)<=1.6: out.setdefault(e,dict(mjd=m,chips=set()))['chips'].add(c)
for e in sorted(out): r0,d0,cv=night(out[e]['mjd']); out[e].update(chips=sorted(out[e]['chips']),ra=r0,dec=d0,cov=cv.tolist()); print(e,'MJD %.4f'%out[e]['mjd'],'place %.4f %.4f'%(r0,d0),'95%% region %.0f x %.0f arcsec'%tuple(2.4477*np.sqrt(np.linalg.eigvalsh(cv))),out[e]['chips'])
json.dump(out,open(D+'out/s1only.json','w'))

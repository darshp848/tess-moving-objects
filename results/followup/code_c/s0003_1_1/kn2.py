"""Mean anomaly free: nearest approach of each listed orbit to the DECam places, and the speed there."""
import sys; from pk import *
def runlist(L,times,places,maxd=3000):
    ob=np.array([obs(t)[1] for t in times]); jd=np.array([obs(t)[0] for t in times]); k=np.round(jd-TG[0]).astype(int); sun=PG[k,0]; ra,de=np.array(places).T; f=link.frame_at(ra[0],de[0]); Y=link.plane(link.unit(ra,de),f)*link.AS; H=[]
    for x in L:
        def d(M):
            el=dict(a=x[2],e=x[3],i=x[4],node=x[5],peri=x[6],M=M,epoch=jd[0]-2400000.5); lt=np.full(len(jd),x[2]/link.C)
            for _ in range(2): q=A.helio(el,jd-2400000.5-lt)+sun-ob; r=np.linalg.norm(q,axis=1); lt=r/link.C
            u=q/r[:,None]; return (link.plane(u,f)*link.AS-Y) if u[0]@f[2]>.1 else np.full((len(jd),2),9e5),r[0]
        m0=min(np.arange(0,360,2.),key=lambda m:np.hypot(*d(m)[0][0]))
        for h in (.2,.02,.002): m0=min(m0+np.arange(-12,13)*h,key=lambda m:np.hypot(*d(m)[0][0]))
        e,r=d(m0); H.append((round(float(np.hypot(*e[0]))),np.round(e[-1]-e[0],1).tolist(),round(float(r),1),round(m0%360,2),x))
    H.sort(key=lambda h:h[0]); [print(h) for h in H if h[0]<maxd]
if __name__=='__main__':
    L=[]; C=dict(P=(22.7,62.,2.5),Q=None)[PKN]
    for s in json.load(open('/home/user/work/kd/supp.json')): L.append((s['name'],s['mpc'],s['a'],s['e'],s['i'],s['node'],s['peri'],s['src'][:40]))
    for l in gzip.open('/home/user/work/kd/mpc/MPCORB.DAT.gz','rt',encoding='latin1'):
        try: w,O,i,e,a=[float(l[x:y]) for x,y in ((37,46),(48,57),(59,68),(70,79),(92,103))]
        except ValueError: continue
        if a>20: L.append((l[166:194].strip(),l[:7],a,e,i,O,w,'MPCORB '+l[117:136]+' M %s ep %s'%(l[26:35].strip(),l[20:25])))
    ic,oc,t=C; S=[x for x in L if None not in x[2:7] and np.hypot(((x[5]-oc+180)%360-180)*np.sin(np.radians(ic)),x[4]-ic)<t]; print(len(S),'orbits tested; columns: distance arcsec, change over the 5 days (E,N), r, M, orbit')
    G=json.load(open(W+'posP.json')); runlist(S,[G[0][0],G[-1][0]],[G[0][1:3],G[-1][1:3]])

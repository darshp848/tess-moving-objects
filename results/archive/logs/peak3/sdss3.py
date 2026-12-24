import sys,json,math,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import q,night,static,final
S=json.load(open('/tmp/claude-0/s/710951617327/scratchpad/p3/sdss_pos.json')); ra,de=S['ra'],S['dec']
r=q.sql("select ra,dec,type,mode,psfMag_r,psfMagErr_g,psfMagErr_r,psfMagErr_i,clean,run from PhotoObjAll where run=5071 and camcol=1 and field between 412 and 414 and mode in (1,2)")
X=np.array([[x['ra'],x['dec'],x['type'],1.0857/max(x['psfMagErr_g'],.001),1.0857/max(x['psfMagErr_r'],.001),1.0857/max(x['psfMagErr_i'],.001),x['psfMag_r'],x['clean']] for x in r]); sn=np.sqrt((X[:,3:6]**2).sum(1)); E,N=night.off(ra,de,X[:,0],X[:,1]); ok=(X[:,2]==6)&(sn>=5); print('objects',len(X),'star-like S/N>=5',ok.sum())
p=night.place(S['jd'],'645'); iv=np.linalg.inv(p[2]+np.eye(2)*.09); rng=np.random.default_rng(5); 
def hits(rm,n):
    h=0
    for _ in range(n):
        t,R=rng.uniform(0,2*np.pi),math.sqrt(rng.uniform(64,rm**2)); d=np.c_[E-R*np.cos(t),N-R*np.sin(t)]; c=(d@iv*d).sum(1); h+=bool((c[ok]<5.99).any())
    return h
print('50 shifted places 8-60":',hits(60,50),'; 5000 places 8-200":',hits(200,5000))
m=dict(g=23.2,r=22.4,i=21.95,z=21.5); st=static.check(ra,de,S['jd'],m); 
k=[x for x in st if x.get('expected',0)>=5]; print(k); c=final.coadd(ra,de,m); print(c); json.dump(dict(static=st,coadd=c),open('/tmp/claude-0/s/710951617327/scratchpad/p3/sdss_static.json','w'),default=float)
a=q.sql("select p.run,p.rerun,p.camcol,p.field,p.psfMag_r,p.type,n.distance from dbo.fGetNearbyObjAllEq(179.16962,28.93447,0.05) n join PhotoObjAll p on p.objID=n.objID"); print('all runs within 3 arcsec',a)
print(q.sql("select distinct run,camcol,field,mjd_r,quality from Field where raMin<179.1696 and raMax>179.1696 and decMin<28.9345 and decMax>28.9345"))

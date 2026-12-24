import sys,numpy as np,math; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3')
import night,meas,q
r=q.sql("select p.objID,p.ra,p.dec,p.raErr,p.decErr,p.psfMag_r,p.psfMagErr_r,p.rowc_r,p.colc_r,p.field from PhotoObjAll p where p.run=5071 and p.camcol=1 and p.field between 411 and 415 and p.type=6 and p.mode in (1,2) and p.psfMag_r between 15 and 21 and p.nChild=0")
S=np.array([[x['ra'],x['dec'],x['psfMag_r'],x['raErr'],x['decErr']] for x in r]); print(len(S))
ra0,de0=179.16962,28.93447; G=meas.gaia(round(ra0,2),round(de0,2),.2); yr=(2453354.96-2457389.)/365.25
gr=G[:,0]+G[:,2]*yr/3.6e6/np.cos(np.radians(G[:,1])); gd=G[:,1]+G[:,3]*yr/3.6e6
ge,gn=night.off(ra0,de0,gr,gd); se,sn=night.off(ra0,de0,S[:,0],S[:,1])
from scipy.spatial import cKDTree
t=cKDTree(np.c_[ge,gn]); d,j=t.query(np.c_[se,sn]); k=(d<1.5)&(G[j,6]<1.4); dE=(ge[j]-se)[k]; dN=(gn[j]-sn)[k]; R=np.hypot(se,sn)[k]; m=S[k,2]; print(k.sum())
for lim in (200,350,600,900):
    for mm in (20,21):
        u=(R<lim)&(m<mm); a,b=dE[u],dN[u]
        for _ in range(5): g=(abs(a-np.median(a))<.25)&(abs(b-np.median(b))<.25)
        print(lim,mm,g.sum(),'Gaia minus SDSS E %.3f +- %.3f N %.3f +- %.3f'%(a[g].mean(),a[g].std()/math.sqrt(g.sum()),b[g].mean(),b[g].std()/math.sqrt(g.sum())),'scatter %.3f %.3f'%(a[g].std(),b[g].std()))

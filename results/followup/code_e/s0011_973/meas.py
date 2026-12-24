"""Positions with a star-width filter; the 2018 night in three parts (z, r, g) to show the motion."""
import r7; from r7 import *; from scipy.optimize import least_squares
r7.TS=(1.2,); f=load('g1'); out=[]
def gfit(D,W,e0,n0,R=4.):
    i,j=int(round((n0+HY)/STP)),int(round((e0+HX)/STP)); k=int(R/STP); d=D[i-k:i+k+1,j-k:j+k+1]; w=W[i-k:i+k+1,j-k:j+k+1]; yy,xx=np.indices(d.shape); y=(yy-k)*STP; x=(xx-k)*STP
    fn=lambda p,w=w:((p[0]*np.exp(-((x-p[1])**2+(y-p[2])**2)/2/p[3]**2)+p[4]-d)*w).ravel()
    best=min((least_squares(fn,[2.,a,b,.9,0.],bounds=([0,-3,-3,.6,-3],[50,3,3,3.,3])) for a in (-1.,0,1.) for b in (-1.,0,1.)),key=lambda r:r.cost); p=best.x; corr=(2*np.sqrt(np.pi)*.63/STP)  # noise is correlated by the 0.63 arcsec smoothing
    C=np.linalg.pinv(best.jac.T@best.jac)*corr**2; return j*STP-HX+p[1],i*STP-HY+p[2],p[0]/np.sqrt(C[0,0]),np.sqrt(C[1,1]),np.sqrt(C[2,2]),p[3]
def group(name,exps):
    r7.KEEP.clear(); NN=night(f,exps,50); K=[k for k in r7.KEEP if k[3] is not None]; D=sum(k[3][0] for k in K); W=sum(k[3][1] for k in K); w=(W>.5*W.max()).astype(float); D=np.where(w>0,D/np.sqrt(np.maximum(W,1)),0); mj=np.mean([k[2] for k in K]); (ra,de),=where(f,[mj],[l.site],2)[0]; return D,w,mj,ra[0],de[0]
Z8=SETS['m18']; G={'z18':Z8[:3],'r18':Z8[6:9],'g18':Z8[9:],'f19g':SETS['f19g'],'f19i':SETS['f19i'],'f20r':SETS['f20r'],'m21b':[('c4d_210302_064519',59275.28211,'i')]}
for nm,ex in G.items():
    D,w,mj,ra,de=group(nm,ex); e,n,s,se,sn,sg=gfit(D,w,0,0); R=ra+e/3600/np.cos(np.radians(de)); Dd=de+n/3600; print('##',nm,'%.5f'%mj,'RA %.6f Dec %.6f S/N %.1f, off g1 E %.2f+-%.2f N %.2f+-%.2f, width sigma %.2f arcsec'%(R,Dd,s,e,se,n,sn,sg),flush=True); out.append((float(mj),float(R),float(Dd),float(np.hypot(np.hypot(se,sn)/1.414,.1)),nm)); np.savez(D11+f'cut_{nm}.npz',D=D,w=w,ra=ra,de=de)
json.dump(out,open(D11+'obs2.json','w'))

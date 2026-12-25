import sys,json,numpy as np,fit as F
from scipy.stats import chi2 as CH
name=sys.argv[1];rhos=[float(x) for x in sys.argv[2:]]
O=F.read(f'rev/old/{name}.psv');A=F.read(f'rev/added/{name}.psv');allr=sorted(O+A,key=lambda r:r['obsTime']);isadd=np.array([r in A for r in allr])
s=F.Obj(allr);t0=np.round(s.jd[~isadd].mean());s.grid(t0,s.jd.min(),s.jd.max());out=dict(object=name)
best=None
for rho in rhos:
    x1=s.obs[0]+rho*s.u[0];x2=s.obs[-1]+rho*s.u[-1];v=(x2-x1)/(s.jd[-1]-s.jd[0]);x=x1+v*(s.t0-s.jd[0])
    try: p,c,_=s.fit(np.r_[x,v],it=10)
    except Exception as e: continue
    print(rho,c,flush=True)
    if best is None or c<best[1]: best=(p,c)
    if c<10*s.n: break
pj,cj,covj=s.fit(best[0],it=25);out['joint']=F.summ(s,pj,cj);out['joint']['elements']=F.elements(s,pj);out['state_bary_equ_au_aud']=pj.tolist()
po,co,covo=s.fit(pj,use=~isadd,it=25);out['old']=F.summ(s,po,co,~isadd);out['old']['elements']=F.elements(s,po)
J=s.jac(po);m=s.miss(po[None])[0];rows=[]
for i in np.where(isadd)[0]:
    Kc=J[i]@covo@J[i].T;e=np.sqrt(np.diag(Kc));w=np.hypot(e,s.sg[i]);rows.append(dict(sub=allr[i]['obsSubID'],t=allr[i]['obsTime'],miss_E_N=m[i].round(3).tolist(),pred_err=e.round(3).tolist(),z=(m[i]/w).round(2).tolist()))
out['added_vs_old_orbit']=rows
Jm=s.jac(pj);m=s.miss(pj[None])[0];z=m/s.sg
out['joint_resid_sigma']=[dict(sub=r['obsSubID'],t=r['obsTime'][:10],added=bool(a),z=zz.round(2).tolist()) for r,a,zz in zip(allr,isadd,z)]
w=1/s.sg;lo=[]
for nt in sorted(set(s.night)):
    o=s.night==nt;u=~o;Ju=(Jm[u]*w[u][:,:,None]).reshape(-1,6);sc=1/np.sqrt((Ju*Ju).sum(0));cov=np.linalg.inv((Ju*sc).T@(Ju*sc))*np.outer(sc,sc);dp=cov@Ju.T@(m[u]*w[u]).ravel()
    c=float((((m[u]-Jm[u]@dp)*w[u])**2).sum());dof=int(2*u.sum()-6);zz=[]
    for i in np.where(o)[0]:
        mi=m[i]-Jm[i]@dp;e=np.sqrt(np.diag(Jm[i]@cov@Jm[i].T));zz.append((mi/np.hypot(e,s.sg[i])).round(2).tolist())
    lo.append(dict(night=allr[np.where(o)[0][0]]['obsTime'][:10],n=int(o.sum()),added=bool(isadd[o].all()),chi2=c,dof=dof,chance=float(CH.sf(c,dof)),z_left_out=zz,max_abs_z=float(np.abs(zz).max())))
out['leave_night_out_linear']=lo
f=max(1,np.sqrt(cj/(2*s.n-6)));w2=w/f;gs=[]
for g in sorted(set(s.group)):
    o=s.group==g;E=np.zeros((s.n,2,2));E[o,0,0]=w2[o,0];E[o,1,1]=w2[o,1];M=np.c_[(Jm*w2[:,:,None]).reshape(-1,6),E.reshape(-1,2)];sc=1/np.sqrt((M*M).sum(0));V=np.linalg.pinv((M*sc).T@(M*sc),rcond=1e-14)*np.outer(sc,sc)
    ev,evec=np.linalg.eigh(V[6:,6:]);gs.append(dict(first=allr[np.where(o)[0][0]]['obsTime'][:10],last=allr[np.where(o)[0][-1]]['obsTime'][:10],n=int(o.sum()),nights=int(len(set(s.night[o]))),linear_3sigma_shift_arcsec=float(3*np.sqrt(ev[1])),least_linear_rise_chi2_for_10arcsec=float(100/ev[1]),worst_direction_deg_E_to_N=float(np.degrees(np.arctan2(evec[1,1],evec[0,1]))%180)))
out['groups_linear']=gs;out['error_scale_used']=float(f)
json.dump(out,open(f'rev/work/fit2_{name}.json','w'),indent=1,default=float);print(name,'DONE',flush=True)

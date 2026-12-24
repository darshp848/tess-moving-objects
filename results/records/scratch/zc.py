# corrected stack: per-image zero level removed, wider control area. Third look for peak 3, after the rule runs.
import re; S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad'
s=open(S+'/zp3b.py').read(); s=s.split("from scipy.ndimage import binary_dilation")[0]
s=s.replace("INN=140","INN=300")
s=s.replace("s1=psi/np.sqrt(np.maximum(phi,1e-12)); nm=","""f0=np.array([np.median((p_/np.maximum(q_,1e-12))[q_>0]) for p_,q_ in zip(psi,phi)]); print('zero level, S/N units per image: median',np.median(f0*np.sqrt(np.median(phi,axis=(1,2)))).round(3),'range',(f0*np.sqrt(np.median(phi,axis=(1,2)))).min().round(2),(f0*np.sqrt(np.median(phi,axis=(1,2)))).max().round(2)); psi=(psi-f0[:,None,None].astype('f4')*phi); s1=psi/np.sqrt(np.maximum(phi,1e-12)); nm=""",1)
s+='''
c_=out; o2=np.array(sorted([o[1] for o in c_ if not o[0]])[::-1][:8]); print('top off',o2.round(2)); print('sd of the final map',np.std(sn).round(2),np.median(sn).round(2))
B=P; dt=[z[i]['mjd']-mj0 for i in ok]; print('best track id',T,'E,N at first,mid,last',[(int(sx[T,q]),int(sy[T,q])) for q in (0,n//2,n-1)])
el_=_q['el']; near=np.where((np.abs(np.array([np.rint(z[i]['E']/1.5)*1.5 for i in ok]).T-sx[T]).max(1)<2)&(np.abs(np.array([np.rint(z[i]['N']/1.5)*1.5 for i in ok]).T-sy[T]).max(1)<2))[0]; print('orbits on the best track',len(near),{k:np.round(v[near][:4],2).tolist() for k,v in el_.items()})
fl=[z[i]['filt'] for i in ok]; 
for F in ('zg','zr','zi'): q=np.array([x==F for x in fl]); print(F,q.sum(),(a[q].sum()/np.sqrt(b_[q].sum())).round(2),'mag',round(25-2.5*np.log10(max(a[q].sum()/b_[q].sum(),1e-9)),2))
d_=np.array(dt)
for lo,hi in ((-46,-30),(-30,-20),(-20,0),(0,10),(10,20),(20,46)): q=(d_>=lo)&(d_<hi); print('days',lo,hi,q.sum(),(a[q].sum()/np.sqrt(max(b_[q].sum(),1e-9))).round(2))
import pickle as pk; pk.dump(dict(on=on,T=T,near=near,q=_k,near_k=_k[near]),open(S+f'/{w}_zbest.pkl','wb'))
'''
open(S+'/zc_run.py','w').write(s)

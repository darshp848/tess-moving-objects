"""Check of the CFHT r magnitudes against Legacy Surveys point sources on the same frames. cfzp.py WORK"""
import re
s=open('/home/user/tess-moving-objects/results/followup/code/n1/c2.py').read().split('def main():')[0]; exec(s)
x_,c_,ep=load(R+'n1_orbit4.json')
for n,ids in NI.items():
    t=[FR[i]['mjd'] for i in ids]; r,d=sky(x_[None],ep,t+[np.mean(t)],'cfht',8.); sig=float(np.median([FR[i]['sig'] for i in ids])); S1,F1,_,_=sn_map(np.nanmedian(np.array([onto(FR[i],r[-1,0],d[-1,0]) for i in ids]),0),sig); S2,F2,nz,_=sn_map(np.nanmedian(np.array([onto(FR[i],r[k,0],d[k,0]) for k,i in enumerate(ids)]),0),sig)
    C=lsraw(*cen,420,LAY,W); m=22.5-2.5*np.log10(np.maximum(C['flux_r'],1e-3)); g_=22.5-2.5*np.log10(np.maximum(C['flux_g'],1e-3)); e,q=off(C['ra'],C['dec'],r[-1,0],d[-1,0]); k=np.array([str(v).strip()=='PSF' for v in C['type']])&(m>17.5)&(m<22)&(abs(e)<115)&(abs(q)<115); f=np.array([F1[np.argmin(abs(g-b))-2:np.argmin(abs(g-b))+3,np.argmin(abs(g-a))-2:np.argmin(abs(g-a))+3].max() for a,b in zip(e[k],q[k])]); u_=f>0; D=(m[k]+2.5*np.log10(np.maximum(f,1e-9)))[u_]; zp=np.median(D); h=np.argmin(abs(g)); fo=F2[h-3:h+4,h-3:h+4].max(); print('night',n,'stars',u_.sum(),'zero point %.2f +- %.2f (header scale 30.00)'%(zp,1.48*np.median(abs(D-zp))/np.sqrt(max(u_.sum(),1))),'object r %.2f'%(zp-2.5*np.log10(fo)))

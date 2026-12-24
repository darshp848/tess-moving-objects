"""Positions from the night maps near the joint orbit, refit with TESS, residuals."""
from ref7 import *; import r7
from scipy.optimize import least_squares
def cen(NN,q,e0,n0,rad=3.):
    z=NN[0][q]; i=int(round((n0+r7.HY)/r7.STP)); j=int(round((e0+r7.HX)/r7.STP)); k=int(rad/r7.STP); s=np.nan_to_num(z[i-k:i+k+1,j-k:j+k+1]); a,b=np.unravel_index(s.argmax(),s.shape); pk=s[a,b]; e,n=e0+(b-k)*r7.STP,n0+(a-k)*r7.STP
    m=np.nan_to_num(z[i-k+a-3:i-k+a+4,j-k+b-3:j-k+b+4]); w=np.clip(m-pk*.5,0,None); yy,xx=np.indices(m.shape)-3; return e+(w*xx).sum()/w.sum()*r7.STP,n+(w*yy).sum()/w.sum()*r7.STP,pk
if __name__=='__main__':
    N={s:pickle.load(open(D11+f'r7_glow_{s}.pkl','rb')) for s in ('m18','f19g','f19i','f20r')}; r=r7.score(list(N.values()),(0,0)); j=r[2]; print(r); obs=[]
    for s,mj in (('m18',58261.20032),('f19g',58529.3215),('f19i',58541.3918),('f20r',58881.35056)):
        n=N[s]; e,no,pk=cen(n,0,n[1][j],n[2][j],2.5); ra=n[3][0]+e/3600/np.cos(np.radians(n[4][0])); de=n[4][0]+no/3600; sg=max(.25,1.3/pk*1.2); obs.append((mj,float(ra),float(de),float(sg),s)); print(s,'RA %.5f Dec %.5f S/N %.1f off joint %.1f %.1f err %.2f'%(ra,de,pk,e-n[1][j],no-n[2][j],sg))
    json.dump(obs,open(D11+'obs1.json','w')); h=min(K37['fwd'],key=lambda h:abs(h['x']-375.45)); f0=load('glow'); m=J('X',[trk(h['track'])],obs=[o[:4] for o in obs],sig=8.); f=m.fit(f0['p']); print('chi2 %.1f, TESS part %.1f, %d ground numbers'%(f['chi'],(f['r'][:36]**2).sum(),2*len(obs)),el(f)); print('ground residuals in sigma',f['r'][36:-2].reshape(-1,2).round(1).tolist()); pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(D11+'g1.pkl','wb')); f=load('g1')
    T=[t for t in pr5.T if not (t[0].startswith('c4d_180523') or '200202' in t[0])]+[('c4d_190715_015718',58679.0820,'z'),('c4d_190715_015919',58679.0833,'z'),('vst 13 Mar',58555.3922,'r'),('vst 17 Mar',58559.3713,'g'),('vst 18 Mar',58560.3900,'g')]; P,_=where(f,[t[1] for t in T],[l.site]*len(T))
    for t,(ra,de) in zip(T,P): V,w=ell(ra,de); print(t[0],t[2],'RA %.5f Dec %.5f  1 sigma %.2f x %.2f'%(ra[0],de[0],w[1],w[0]))

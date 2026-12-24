from jt2 import *; import pr3,pr5; from pr3 import where,ell,load
O_=[(59275.28211,200.66779,-31.05655,3.0),(59274.32833,200.7298,-31.0573,4.0)]
if __name__=='__main__':
    h=min(K37['fwd'],key=lambda h:abs(h['x']-375.45)); S0=c.cloud(11,tr(XT),n=6000,sig=8.,seed=1); m=J('X',[trk(h['track'])],obs=O_,sig=8.); f,L=m.best(S0,n=3); print('chi2 %.2f'%f['chi'],L,el(f)); pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(D11+'glow.pkl','wb')); f=load('glow'); X=[t for t in pr5.T if t[1]<59000 or t[1]>59400]; X=[('c4d_190215_074213',58529.3215,'g'),('c4d_190227_092325',58541.3918,'i'),('c4d_190715_015919',58679.0833,'z')]+X; P,_=where(f,[t[1] for t in X],[l.site]*len(X))
    for t,(ra,de) in zip(X,P): V,w=ell(ra,de); print(t[0],t[2],'RA %.5f Dec %.5f  1 sigma %.1f x %.1f'%(ra[0],de[0],w[1],w[0]))

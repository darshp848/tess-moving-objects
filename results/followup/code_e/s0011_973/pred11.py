"""Predicted places and 1-sigma ellipses: backward cloud (12"/9 points -> 4" position, 0.46"/day) and forward cloud."""
from c11 import *; import pickle
IM={'X':[('c4d_190215_074213',58529.3215,'g'),('c4d_190227_092325',58541.3918,'i'),('c4d_190715_015718',58679.0820,'z'),('c4d_190715_015919',58679.0833,'z')],
    'C':[('c4d_190214_081646',58528.3455,'g'),('c4d_190219_081030',58533.3410,'z'),('c4d_190227_075809',58541.3326,'i')]}
def site(j):  # CTIO
    from predict_images import site as s; return s(j)
def clouds(k):
    t=tr(XT if k=='X' else XC); S=c.cloud(11,t,n=4000,sig=8.,seed=1); r=[('all',S,np.ones(4000,bool))]
    if k=='X':
        F=c.cloud(11,t,n=30000,sig=30.,seed=2); f=(F['el']['i']<90)&(F['el']['r']>7); print('forward share with 30 arcsec per point',f.mean(),{q:c.pc(F['el'][q][f]) for q in 'raei'}); r.append(('fwd',F,f))
    return r
if __name__=='__main__':
    out={}
    for k in 'XC':
        for lab,S,m in clouds(k):
            if lab=='all': print(k,'chi2min',S['chi_min'],{q:c.pc(S['el'][q]) for q in 'raeiq'})
            for (im,mj,b),(ra,de) in zip(IM[k],c.places(S,[i[1]+2400000.5+69.184/86400 for i in IM[k]],site)):
                ra,de=ra[m],de[m]; a0,d0=np.median(ra),np.median(de); cd=np.cos(np.radians(d0)); V=np.cov(np.array([(ra-a0)*cd,de-d0])*3600); w=np.sqrt(np.linalg.eigvalsh(V)); out[f'{k} {lab} {im}']=dict(ra=a0,dec=d0,cov=V.tolist(),mjd=mj,band=b)
                print(f'{k} {lab} {im} {mj} {b} RA {a0:.5f} Dec {d0:.5f} axes {w[1]:.1f} x {w[0]:.1f} arcsec corr {V[0,1]/np.sqrt(V[0,0]*V[1,1]):.2f} 95% area {np.pi*5.99*w[0]*w[1]:.0f}')
    json.dump(out,open('/root/work/fu11/pred11.json','w'))

from fit6 import *
def rep(l,tr,g,p):
    m=M(tr,g); p,C,c2=fit(m,p); d=draw(p,C); e=orb.els(d); b=orb.els(p[None]); print('**',l,'chi2 %.2f for %d numbers'%(c2,m.nd),{k:'%.4f +- %.4f'%(b[k][0],np.std(v)) for k,v in e.items()},flush=True); return p,C,c2

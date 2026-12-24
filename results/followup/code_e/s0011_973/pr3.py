"""Places from the two TESS tracks only."""
from jt2 import *; import vs11
def load(n): 
    f=pickle.load(open(D11+n+'.pkl','rb')); f['g']=c.M(11,tr(XT)); return f
def where(f,mj,site,n=400):
    S=orbit.pack(f['fr'],draws(f,n),np.zeros(1)); O=orbit.Orbits(S['bary'],S['jd'],min([nbody.tdb(min(mj)),S['jd'].min()])-5,max([nbody.tdb(max(mj)),S['jd'].max()])+5); return [known.unit2sky(O.seen(nbody.tdb(m),np.asarray(s(nbody.tdb(m))))[0]) for m,s in zip(mj,site)],O
def ell(ra,de,extra=0.):
    cd=np.cos(np.radians(de[0])); V=np.cov(np.array([(ra[1:]-ra[0])*cd,de[1:]-de[0]])*3600)+extra**2*np.eye(2); w=np.sqrt(np.linalg.eigvalsh(V)); return V,w
EXP=[('c4d_190215_074213',58529.3215,'g','d'),('c4d_190227_092325',58541.3918,'i','d'),('c4d_190715_015718',58679.0820,'z','d'),('c4d_190715_015919',58679.0833,'z','d')]+[(a,b,d,'v') for a,b,d in vs11.IMV]
if __name__=='__main__':
    f=load('free_8'); P,O=where(f,[e[1] for e in EXP],[l.site if e[3]=='d' else vs11.site for e in EXP])
    for e,(ra,de) in zip(EXP,P): V,w=ell(ra,de); print(e[0],'%.4f'%e[1],e[2],'RA %.5f Dec %.5f  1 sigma %.2f x %.2f arcsec'%(ra[0],de[0],w[1],w[0]))

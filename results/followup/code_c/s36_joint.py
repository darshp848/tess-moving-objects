"""s36_joint.py OUT : ZTF season S/N surface, TESS track and single DECam positions in one orbit; prediction for the other images; GCT0088 numbers beside it."""
import s36_zfit as Z; from s36_zfit import *; import s36_pl as pl
from scipy.optimize import least_squares
POS=json.load(open(W+'pos.json'))       # list of [image, mjd mid, ra, dec, sigma arcsec]
def ground(P,pos,wide=0.):
    if not pos: return np.zeros((len(P),0))
    u=places(P,[orb.obs(p[1],'decam') for p in pos]); r=[]
    for i,p in enumerate(pos): f=link.frame_at(p[2],p[3]); d=u[:,i]/(u[:,i]@f[2])[:,None]; s=np.hypot(p[4],wide)/link.AS; r+=[d@f[0]/s,d@f[1]/s]
    return np.stack(r,1)
def season_set():
    R=[r for r in json.load(open(W+'zl_season.json')) if r['info']<33554432 and r['maglim']>=19.0]; return Set(R,np.load(W+'ch1.npy'))
def fit(S,start,pos,log=print):
    ch=start
    for wide,n in ((3.,150),(.7,150),(.2,150),(0.,300)):
        p,z,ch,_=sample(S,ch[np.random.default_rng(1).permutation(len(ch))[:3000]],n,96,seed=2,extra=lambda Q:-.5*(ground(Q,pos,wide)**2).sum(1)); log('  widened by',wide,'S/N %.2f'%z,'ground chi2 %.2f'%(ground(p[None],pos)**2).sum(),'TESS chi2 %.2f'%tess_chi2(p[None])[0],flush=True)
    return p,z,ch
if __name__=='__main__':
    from s36_bary import el,MT
    out=sys.argv[1] if len(sys.argv)>1 else 'x'
    S=season_set(); p,z,ch=fit(S,np.load(W+(sys.argv[2] if len(sys.argv)>2 else 'ch3.npy')),POS); np.save(W+out+'.npy',ch); np.save(W+out+'_best.npy',p)
    b=np.array([el(orb.state(x),MT) for x in ch[::max(1,len(ch)//400)]]); print('barycentric at JD %.1f:'%T0,' '.join('%s %.4f+-%.4f'%(k,m,s) for k,m,s in zip(('a','e','i','node','peri','M'),np.median(b,0),b.std(0)))); print('GCT0088                          a 24.163 e 0.4885 i 29.193 node 44.377 peri 294.616'); print('heliocentric',show(ch)); print('state (bary ICRF, au, au/d) at',T0,orb.state(p).tolist()); print('S/N by season part',season(S,p,[-90,-60,-32,-16,0,16,32,60,90,137]))
    C=ch[::max(1,len(ch)//1000)]
    for k in ('c4d_180901_091721','c4d_180908_040259','c4d_180911_034408','c4d_180911_034902','c4d_191009_032829'):
        m,V=pl.place(C,k); print(k,'RA %.6f Dec %.6f'%tuple(m),'cov %.3f %.3f %.3f'%(V[0,0],V[0,1],V[1,1]))

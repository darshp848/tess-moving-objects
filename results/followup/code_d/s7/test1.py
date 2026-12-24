"""Test of frozen predictions on Data Lab images. test1.py PREDFILE ref ..."""
import sys,json,re,time,numpy as np,warnings; warnings.filterwarnings('ignore')
A_=sys.argv; sys.argv=['dec2.py']
src=open('/home/user/tess-moving-objects/results/followup/code_d/s7/dec2.py').read(); exec(src[:src.index("h,S=pickle.load")]); exec(src[src.index("class Im:"):src.index("I=[Im(")])
import archives as A; from pathlib import Path
from check import smap
def catalog(ra,de,r=.055):
    """Legacy DR10 sources around a place, from Data Lab."""
    fn=Path(O+f'cat_{ra:.3f}_{de:.3f}.csv'); k=0
    while not fn.exists() and k<12:
        k+=1
        try:
            t=A.get('https://datalab.noirlab.edu/tap/sync',dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=f"SELECT ra,dec,type,mag_g,mag_r,mag_i,mag_z FROM ls_dr10.tractor WHERE ra BETWEEN {ra-r:.5f} AND {ra+r:.5f} AND dec BETWEEN {de-r:.5f} AND {de+r:.5f}"),timeout=60,tries=1).text
            if t.startswith('ra,'): fn.write_text(t)
        except Exception as e: pass
        if not fn.exists(): time.sleep(4)
    R=list(csv.DictReader(open(fn))); g=lambda v: float(v) if v not in ('','null') else np.nan
    return np.array([(g(q['ra']),g(q['dec'])) for q in R]),{b:np.where(np.isfinite(z:=np.array([g(q['mag_'+b]) for q in R])),z,np.nan) for b in 'griz'},np.array([q['type'] for q in R])
def run(P,ref,wide=0.):
    q=next(z for z in P if ref.startswith(z['ref'])); fl=sorted(Path(O).glob(ref+'_[0-9]*.fits')); e=fl[0].stem.split('_')[-1]; s=Im(ref.replace('_ooi_','_oo%s_')+'_'+e,q['ra'],q['de'],q['exp']); cd=np.cos(np.radians(q['de'])); rd,mg,ty=catalog(q['ra'],q['de']); T=cKDTree(np.c_[rd[:,0]*cd,rd[:,1]]*3600); p=s.peaks(3.5); d,k=T.query(np.c_[p[:,0]*cd,p[:,1]]*3600); b=q['filt']; ref_m={'g':mg['g'],'r':mg['r'],'z':mg['z'],'i':mg['r']-.6*(mg['r']-mg['z']),'V':(mg['g']+mg['r'])/2,'VR':(mg['g']+mg['r'])/2}[b]
    g=(p[:,2]>20)&(d<1.5)&(ty[k]=='PSF')&(mg['r'][k]>16.5)&(mg['r'][k]<22); ox=np.median((p[g,0]-rd[k[g],0])*cd*3600); oy=np.median((p[g,1]-rd[k[g],1])*3600); s.off=(ox,oy); s.dm=float(np.nanmedian(p[g,3]-ref_m[k[g]])); p[:,0]-=ox/3600/cd; p[:,1]-=oy/3600; p[:,3]-=s.dm; d,k=T.query(np.c_[p[:,0]*cd,p[:,1]]*3600)
    cv=np.array(q['cov'])+np.eye(2)*.1**2; iv=np.linalg.inv(cv); L=np.sqrt(np.linalg.eigvalsh(cv)[::-1]); lim=max(5.99,(.5/L[1])**2); chi=lambda x,y: iv[0,0]*x*x+2*iv[0,1]*x*y+iv[1,1]*y*y; x,y=(p[:,0]-q['ra'])*cd*3600,(p[:,1]-q['de'])*3600; c=chi(x,y); r=np.hypot(s.E-ox,s.N-oy); dep=s.zp-s.dm-2.5*np.log10(5*np.median(s.err[r<3]))
    print('==',ref,b,'day %.1f'%q['day'],'pred %.6f %.6f'%(q['ra'],q['de']),'1 sigma %.2f x %.2f"'%tuple(L),'stars',int(g.sum()),'offset',np.round((ox,oy),2),'FWHM" %.2f'%(s.sig*2.355*.263),'depth5 %.2f'%dep,'masked within 2":',int(s.bad[r<2].sum()),flush=True)
    near=[z for z in f.legacy_at(q['ra'],q['de']) if z[1][4:10]!=q['ref'][4:10]]; half=int(max(150,3.5*L[0]/.262+40)); ot=[]
    for n_,rf in near[:12]:
        try: m=smap(n_,q['ra'],q['de'],half)
        except Exception as e_: continue
        if m is not None and not m[4][np.hypot((m[1]-q['ra'])*cd,m[2]-q['de'])*3600<2].any(): ot.append((rf,*m[:3]))
    def veto(a,b):
        v=[]
        for o in ot:
            w=np.hypot((o[2]-a)*cd,o[3]-b)*3600<.6
            if w.any(): v.append(float(o[1][w].max()))
        return v
    lone=[]; w=(p[:,2]>=5)&(np.hypot(x,y)<min(half*.26-2,110))
    for i in np.where(w)[0]:
        if d[i]<1.: continue
        v=veto(*p[i,:2])
        if len(v)>=3 and max(v)<3.5: lone.append(i)
    rng=np.random.default_rng(1); R=min(half*.26-2,110)*.7; cnt=sum(any(chi(x[i]-a,y[i]-b_)<lim for i in lone) for a,b_ in rng.uniform(-R,R,(200,2))); print('   images of other nights',len(ot),'lone sources',len(lone),'shifted places that pass %d/200'%cnt)
    for i in np.argsort(c)[:12]:
        if c[i]<max(16,lim*2): v=veto(*p[i,:2]); print('     E %.2f N %.2f chi2 %.1f S/N %.1f mag %.2f sharp %.2f catalog source at %.1f" other nights max %.1f of %d  RA %.6f Dec %.6f'%(x[i],y[i],c[i],p[i,2],p[i,3],p[i,4],d[i],max(v) if v else np.nan,len(v),p[i,0],p[i,1]),'PASS' if i in lone and c[i]<lim else '')
if __name__=='__main__':
    P=json.load(open(D+A_[1])); 
    for r in A_[2:]: run(P,r)

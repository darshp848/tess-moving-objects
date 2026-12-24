import sys,json,pickle,numpy as np
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; sys.path.insert(0,S); import rf
Q={q['image']:q for q in json.load(open(S+'phot3.json'))}; R=json.load(open(S+'j3_ssois.json')); m={r['image'][:17]:r['mjd']+r['exptime']/2/86400 for r in R if r['archive']=='decam'}
D=[(m[k],q['ra'],q['dec'],max(q['sig'],.06),'decam') for k,q in Q.items()]; A=rf.D+D
def rep(l,d):
    x,C,a,b,c2=rf.fit(d,wprior=.3,it=25); print(l,'chi2 %.1f for %d numbers, 6 parameters'%(c2,2*len(d)),'residuals E',a.round(2),'N',b.round(2)); print('   ',rf.show(rf.draw(x,C)),flush=True); return x,C,c2
rep('DECam 2018 + 2021 only',D); x,C,c2=rep('all',A); pickle.dump((x,C),open(S+'fit3b.pkl','wb')); json.dump(A,open(S+'astrom3.json','w'))
# without the TESS prior
x0=rf.fit(A,wprior=1e-3,it=30); print('no TESS prior: chi2',round(x0[4],1),rf.show(rf.draw(x0[0],x0[1])))
# TESS S/N on this orbit
from search import orbit,joint; from search.stack import Field; F1,F2=Field(S+'s0023_1_2','slow'),Field(S+'s0050_1_2','slow'); p=np.r_[(rf.mu+rf.Lc@x)[None],rf.draw(x,C,100)]; h1=rf.h; h2=json.load(open(S+'p3b.json'))
M=orbit.Model(F1,h1['x'],h1['y']); fa=joint.Far(F2,h2,rf.fr); q1,q2=M.path(p),fa.path(p); z1,z2=orbit.zscore(F1,q1,orbit.tile_norm(F1,h1)),orbit.zscore(F2,q2,fa.norm); print('TESS S/N on the ground-based orbit: S23 %.2f S50 %.2f'%(z1[0],z2[0])); r=np.random.default_rng(0); print('grid of +-1 px offsets: S23',[orbit.zscore(F1,q1[:1]+[a,b],orbit.tile_norm(F1,h1))[0].round(1) for a,b in ((.5,0),(-.5,0),(0,.5),(0,-.5))],'S50',[orbit.zscore(F2,q2[:1]+[a,b],fa.norm)[0].round(1) for a,b in ((.5,0),(-.5,0),(0,.5),(0,-.5))])
from search.clib import direct; from search import clean
for F,q,hh in ((F1,q1,h1),(F2,q2,h2)):
    a,c=direct(F.N,F.D,q[:1,:,0],q[:1,:,1],np.zeros(len(F.t),'i4'),1,clean.UN,clean.UD); g=np.load(F.d/'norm_slow.npy')[int(hh['y'])//128,int(hh['x'])//128]; f=a[0,0]/c[0,0]/np.sqrt(g); print('TESS flux %.3f +- %.3f e/s, T %.2f'%(f,f/(a[0,0]/np.sqrt(c[0,0])/.8),20.44-2.5*np.log10(f)))
s=rf.sky(rf.draw(x,C),[rf.obs(a[0],a[4]) for a in A]); 
print('next predictions:'); 
for r in R:
    if r['archive'] in ('decam','hsc','cfht') and not 60<r['day']<120 and not r['image'][:17] in Q:
        s=rf.sky(rf.draw(x,C),[rf.obs(r['mjd']+r['exptime']/2/86400,r['archive'])])[0]; r['ra'],r['dec']=float(np.median(s[0])),float(np.median(s[1])); r['sdE'],r['sdN']=float(np.std(s[0])*np.cos(np.radians(r['dec']))*3600),float(np.std(s[1])*3600); print(r['archive'],r['image'][:26],round(r['day']),r['filt'][:9],r['exptime'],'%.5f %.5f sd %.2f %.2f'%(r['ra'],r['dec'],r['sdE'],r['sdN']))
json.dump([r for r in R if 'sdE' in r and r['archive']!='ps1'],open(S+'fur3b.json','w'))

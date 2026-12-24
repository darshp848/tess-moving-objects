import sys;sys.path.insert(0,'code')
from anchor import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
C=['#2a78d6','#eb6834'] if len(sys.argv)<2 else sys.argv[1].split(',')
q,s=prep(['b1','b2']);c=q[(q.fr>.02)&(q.fr<.90)];INK='#0b0b0b';MUT='#52514e'
plt.rcParams.update({'font.size':10,'text.color':INK,'axes.labelcolor':MUT,'xtick.color':MUT,'ytick.color':MUT,'font.family':'DejaVu Sans'})
f,ax=plt.subplots(1,3,figsize=(11,3.9),sharey=True,facecolor='#fcfcfb');B=np.r_[17.5,18,18.5,19,19.4,19.7,20,20.2,20.4,20.6,20.8,21,21.2]
for a,(lo,hi,t) in zip(ax,((1000,1284,'Start of mission (rev 1076-1284)'),(1454,3760,'Rev 1454-3760'),(3760,9200,'Rev 3760-9103'))):
    a.set_facecolor('#fcfcfb');z=c[(c.rev>=lo)&(c.rev<hi)]
    for F in(0,1):
        w=z[z.fov==F];g=w.groupby(pd.cut(w.Gp,B),observed=True);n=g.size();k=g.det.sum();x=g.Gp.mean();p=k/n;o=n>=15
        e=1/(1+1/n);m=(p+.5/n)*e;h=np.sqrt(p*(1-p)/n+.25/n**2)*e
        a.errorbar(x[o]+(-.012 if F==0 else .012),p[o],yerr=[np.maximum(0,p-m+h)[o],np.maximum(0,m+h-p)[o]],color=C[F],lw=2,marker='o',ms=6,mec='#fcfcfb',mew=1.2,elinewidth=1,label=f'Field of view {F+1}')
    a.set_title(f'{t}\n{len(z):,} transits',fontsize=10,color=INK,loc='left');a.set_xlim(17.5,21.3);a.set_ylim(0,1.03);a.grid(axis='y',color='#e1e0d9',lw=.7);a.set_axisbelow(True)
    for k in('top','right','left'):a.spines[k].set_visible(False)
    a.spines['bottom'].set_color('#c3c2b7');a.tick_params(length=0);a.set_xlabel('Object brightness, G on board')
ax[0].set_ylabel('Share of transits with a detection');ax[0].legend(frameon=False,loc='lower left')
f.suptitle('How often the Gaia on-board log holds a known object at 5.4 to 30 au',x=.01,ha='left',fontsize=12,color=INK)
f.text(.01,.01,'687 known objects (mostly Jupiter Trojans), transits away from CCD edges. Bars: 68% binomial range. Losses in our own processing are not included.',fontsize=8,color=MUT)
f.tight_layout(rect=(0,.04,1,.97));f.savefig('/home/user/tess-moving-objects/gaia/c/detection-curve.png',dpi=140)

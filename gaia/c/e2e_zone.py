import sys;sys.path.insert(0,'code')
from ana2 import *
g=pd.read_csv('endtoend.csv',index_col=0);d=load(['b1','b2']);d=d[d.sp.isin(g.index)&d.good&d.obs&(d.r>5.5)]
R,D=np.radians(d.ra),np.radians(d.dec);g0,d0=np.radians(192.85948),np.radians(27.12825);d['bg']=np.degrees(np.arcsin(np.sin(D)*np.sin(d0)+np.cos(D)*np.cos(d0)*np.cos(R-g0)))
g['fp']=(d.bg.abs()<15).groupby(d.sp).mean();g['dens']=d.nbg.groupby(d.sp).mean()
B=[10,20,20.5,20.75,21]
for n,z in g[(g.kind=='trojan')].groupby(pd.cut(g[g.kind=='trojan'].fp,[-.01,.25,.6,1])):
    print('share of crossings at |b|<15:',n);print(z.groupby(pd.cut(z.Gp,B),observed=True).recr.agg(['size','mean']).round(2).T.to_string())
B=[17.5,19,19.5,20,20.25,20.5,20.75,21,21.5]
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
INK,MUT='#0b0b0b','#52514e';plt.rcParams.update({'font.size':10,'text.color':INK,'axes.labelcolor':MUT,'xtick.color':MUT,'ytick.color':MUT})
f,a=plt.subplots(figsize=(7.6,4.4),facecolor='#fcfcfb');a.set_facecolor('#fcfcfb')
for k,c,l,o in(('trojan','#2a78d6','Jupiter Trojans beyond 5.55 au',-.02),('distant','#eb6834','Centaurs and other distant objects, 5.5-30 au',.02)):
    z=g[g.kind==k];q=z.groupby(pd.cut(z.Gp,B),observed=True);n=q.size();r=q.recr.sum();x=q.Gp.mean()+o;p=r/n
    e=1/(1+1/n);m=(p+.5/n)*e;h=np.sqrt(p*(1-p)/n+.25/n**2)*e
    a.errorbar(x,p,yerr=[np.maximum(0,p-m+h),np.maximum(0,m+h-p)],color=c,lw=2,marker='o',ms=7,mec='#fcfcfb',mew=1.2,elinewidth=1,label=f'{l} ({n.sum()})')
a.set_ylim(0,1.05);a.set_xlim(17.9,21.4);a.grid(axis='y',color='#e1e0d9',lw=.7);a.set_axisbelow(True)
for s in('top','right','left'):a.spines[s].set_visible(False)
a.spines['bottom'].set_color('#c3c2b7');a.tick_params(length=0);a.legend(frameon=False,loc='lower left');a.set_xlabel('Predicted brightness, G on board (JPL V minus 0.09)');a.set_ylabel('Share found by the full blind search')
a.set_title('Known objects found blind by the whole-mission search',loc='left',fontsize=12,color=INK)
f.text(.01,.01,'Objects crossed by Gaia 8 times or more. All rules except the distance limit. Bars: 68% binomial range.',fontsize=8,color=MUT);f.tight_layout(rect=(0,.03,1,1));f.savefig('/home/user/tess-moving-objects/gaia/c/end-to-end.png',dpi=140)

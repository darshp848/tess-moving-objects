import numpy as np,pandas as pd,healpy as hp,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from eph import *
o=pd.read_csv('../sky_score_nside8_ring.csv'); d=pd.read_csv('../recov.csv'); d=d[(d.year>=2012)&d.V.between(19.3,20.7)]
fig=plt.figure(figsize=(13,9.2)); gx=np.linspace(-180,180,721); gy=np.linspace(-90,90,361); X,Y=np.meshgrid(gx,gy); px=hp.ang2pix(8,(180-X)%360,Y,lonlat=True)
R=lambda ra:np.radians(180-ra)
def curves(ax):
    t=np.linspace(0,360,2000); g=np.radians(t)
    for q,c,ls in ((0,'k','-'),):
        dec=np.degrees(np.arcsin(np.sin(EPS)*np.sin(g))); ra=np.degrees(np.arctan2(np.sin(g)*np.cos(EPS),np.cos(g)))%360; k=np.argsort(ra); ax.plot(R(ra[k]),np.radians(dec[k]),'k--',lw=1.1,label='ecliptic')
    r,dd=np.meshgrid(np.arange(0,361,1.),np.arange(-90,90.5,1.)); ax.contour(R(r),np.radians(dd),np.abs(gal_b(r,dd)),[15],colors='#444',linewidths=.9)
    ax.set_xticks(np.radians([-120,-60,0,60,120])); ax.set_xticklabels(['20h','16h','12h','8h','4h'],fontsize=8); ax.tick_params(axis='y',labelsize=8); ax.grid(alpha=.25,lw=.5)
for n,(c,t,cm,vm,lab) in enumerate((('score','Estimated chance to be still unlisted (V 19.5-20.5, 5.5-30 au)','Blues',.45,'chance, by position in mid-2017'),('deep_nights_per_year','Stated pointings: nights per year to mag 21 or deeper, 2014-26','Greens',25,'nights per year (Mt Lemmon, Pan-STARRS, Bok, Spacewatch)'))):
    ax=fig.add_subplot(2,2,n+1,projection='mollweide'); im=ax.pcolormesh(np.radians(X),np.radians(Y),o[c].values[px],cmap=cm,vmin=0,vmax=vm,shading='auto',rasterized=True); curves(ax); ax.set_title(t,fontsize=10.5,pad=12); cb=fig.colorbar(im,ax=ax,orientation='horizontal',pad=.06,shrink=.8); cb.set_label(lab,fontsize=9)
def bars(ax,g,labs,sets,cols,title,xl):
    for k,(nm,q) in enumerate(sets):
        for i,m in enumerate(g(q)):
            n=m.sum(); s=q[m].ok2.sum(); x=i+(k-(len(sets)-1)/2)*.38
            if n==0: continue
            f=s/n; e=np.sqrt(max(f*(1-f),.25/n)/n); ax.bar(x,f,.36,color=cols[k],label=nm if i==0 else None); ax.errorbar(x,f,e if s else [[0],[e]],color='#333',lw=1); ax.text(x,f+e+.02+(.05 if k==1 and len(sets)>1 and i>=4 else 0),f'{s}/{n}',ha='center',fontsize=7)
    ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs); ax.set_ylim(0,1.15); ax.set_title(title,fontsize=10.5); ax.set_xlabel(xl); ax.set_ylabel('fraction of oppositions recovered',fontsize=9); ax.spines[['top','right']].set_visible(False)
ab=d.b.abs(); cen=(d.l<60)|(d.l>300); ed=[0,5,10,15,20,30,90]; n=d[d.dec>-30]
gg=lambda q:[(q.b.abs()>=a)&(q.b.abs()<b) for a,b in zip(ed[:-1],ed[1:])]
ax=fig.add_subplot(2,2,3); bars(ax,gg,[f'{a}-{b}' for a,b in zip(ed[:-1],ed[1:])],[('Galactic-centre side',n[(n.l<60)|(n.l>300)]),('rest of the band',n[~((n.l<60)|(n.l>300))])],['#c2571a','#2a6fb0'],'Known Trojans and Centaurs, V 19.3-20.7, 2012-26, dec > -30','|Galactic latitude| (deg)'); ax.legend(fontsize=8,loc='upper left',frameon=False)
de=[-90,-45,-30,-20,0,30,90]; h=lambda q:[(q.dec>=a)&(q.dec<b) for a,b in zip(de[:-1],de[1:])]
ax=fig.add_subplot(2,2,4); bars(ax,h,[f'{a}..{b}' for a,b in zip(de[:-1],de[1:])],[('',d[ab>15])],['#2a6fb0'],'Same objects, |b| > 15, by declination','declination (deg)')
fig.text(.5,.01,'Maps: RA increases to the left. Dashed: ecliptic. Grey: |b| = 15. "Recovered" = 2 nights within 30 days with 3+ positions from one survey telescope.',ha='center',fontsize=8.5)
fig.subplots_adjust(hspace=.32,bottom=.09,top=.95,left=.06,right=.98); fig.savefig('../sky.png',dpi=95)
c=n[(n.b.abs()<10)&((n.l<60)|(n.l>300))]; print('centre |b|<10',len(c),c.obj.nunique(),c.ok2.sum(),'zero-night',(c.n==0).mean()); s=d[(ab>15)&(d.dec<-45)]; print('dec<-45',len(s),s.obj.nunique(),s.ok2.sum()); s=d[(ab>15)&(d.dec<-30)]; print('dec<-30',len(s),s.obj.nunique(),s.ok2.sum())
s=d[(ab>20)&(d.dec>-20)]; print('good',len(s),s.obj.nunique(),s.ok2.mean())

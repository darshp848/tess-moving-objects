from env import *
from search import followup as f
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
for ref in ('190227_092325','190215_074213'):
    J=json.load(open(SC/f'dg_{ref}.json')); im={c:f.ccd_image(c,'ls-dr10',SC/'ccd') for c in J['chips']}
    e=[d for d in J['det'] if d['n_other']>=2 and True and d['max_other']<3.7 and 6<d['x']<2040 and 6<d['y']<4087 and 21<d['mag']<23.6]; e.sort(key=lambda d:d['near_orbit']); print(ref,len(e)); [print(i,round(d['ra'],5),round(d['dec'],5),round(d['mag'],2),'sn',round(d['sn'],1),'oth',round(d['max_other'],1),d['n_other'],'near',round(d['near_orbit'],1),'cat',round(d['cat_sep'],1),round(d['cat_flux'],2)) for i,d in enumerate(e) if d['near_orbit']<25]
    fig,ax=plt.subplots(6,12,figsize=(18,9)); 
    for a in ax.ravel(): a.axis('off')
    for d,a in zip(e,ax.ravel()):
        s=np.array(im[d['chip']][0][max(0,d['y']-12):d['y']+13,max(0,d['x']-12):d['x']+13],float); m=np.median(s); a.imshow(s,vmin=m-.05*(s.max()-m),vmax=m+.6*(s[8:17,8:17].max()-m),cmap='gray',origin='lower'); a.set_title(f"{d['mag']:.1f} n{d['near_orbit']:.0f} o{d['max_other']:.0f} {d['E']:.0f},{d['N']:.0f}",fontsize=7)
    fig.tight_layout(); fig.savefig(SC/f'dbf_{ref[:6]}.png',dpi=60)

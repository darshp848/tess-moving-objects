import sys; sys.argv=['x']; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_d')
from decam import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
z=np.load('dec/diff.npz'); sn,b=z['sn'],z['b']; w=WCS(sel(EXP[1][0],'ooi').header)
ra,de=(5+44/60+3.39/3600)*15,11+39/60+10.1/3600; x,y=w.all_world2pix(ra,de,0); print('RW100 predicted px',x,y); X,Y=int(x),int(y); s=sn[Y-60:Y+61,X-60:X+61]; p=np.argwhere((s==maximum_filter(s,9))&(s>5)); [print('  peak S/N',round(float(s[a,c]),1),'E,N "',np.round([(w.all_pix2world(X-60+c,Y-60+a,0)[0]-ra)*.98*3600,(w.all_pix2world(X-60+c,Y-60+a,0)[1]-de)*3600],1)) for a,c in p]
h,S=pickle.load(open(D0/'orbit.pkl','rb')); C=orbits(S,4000,5,.05); fig,ax=plt.subplots(2,2,figsize=(13,11))
for q,t in enumerate((58494.11595,58495.11553)):
    ra,de,_,_=C.middle(t,'decam'); e,n=f.offsets(C.at(t,'decam'),ra,de); x,y=w.all_world2pix(ra+e/3600/.9796,de+n/3600,0); X,Y=int(np.median(x)),int(np.median(y)); g=np.s_[Y-220:Y+221,X-240:X+241]; o=[X-240,X+240,Y-220,Y+220]
    ax[q,0].imshow(b[g],origin='lower',vmin=-40,vmax=200,cmap='gray_r',extent=o); ax[q,1].imshow(sn[g],origin='lower',vmin=-6,vmax=6,cmap='RdBu_r',extent=o); [a.plot(x[::8],y[::8],'g,',alpha=.6) for a in ax[q]]; ax[q,0].set_title(f'night {q+1} place on the 12 January image'); ax[q,1].set_title(f'S/N of night 1 minus night 2, place of night {q+1}')
plt.tight_layout(); plt.savefig('decam_region.png',dpi=65)

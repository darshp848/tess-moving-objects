from run import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
d,w,f,t=load('data/control.npz')
F,T=prep(f,t)
v,D=paths(T,w)
r=json.loads(Path('data/control.results.json').read_text())['forward'][0]
xy=D[r['idx']]+r['xy']
fig,axs=plt.subplots(1,3,figsize=(10,3.7),facecolor='#0d1e32')
for ax,sl,title in zip(axs,[slice(None,len(F)//2),slice(len(F)//2,None),slice(None)],['First half','Second half','All usable bins']):
    J=F[sl];XX=xy[sl];tiles=[]
    for u,(x,y) in zip(J,XX):
        x,y=round(x),round(y)
        if 10<=x<u.shape[1]-10 and 10<=y<u.shape[0]-10:tiles.append(u[y-10:y+11,x-10:x+11])
    stack=np.nanmean(tiles,axis=0)
    ax.imshow(stack,origin='lower',vmin=-.4,vmax=2.5,cmap='magma',interpolation='nearest')
    ax.set_title(title,color='white',pad=10)
    ax.axis('off')
    ax.add_patch(plt.Circle((10,10),3.5,edgecolor='#50f0de',fill=False,lw=1.1))
fig.tight_layout()
fig.savefig('control.png',dpi=145,bbox_inches='tight')


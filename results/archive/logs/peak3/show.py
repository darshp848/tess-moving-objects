import json,sys,pickle,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
n=sys.argv[1]; st,o=pickle.load(open(f'st_{n}.pkl','rb')); print({k:(np.round(v,3).tolist() if isinstance(v,(float,list)) and k not in('images','per_image_sn') else v) for k,v in o.items() if k not in ('images',)})
fig,ax=plt.subplots(1,2,figsize=(12,6)); e=[st['ax'][0],st['ax'][-1]]*2; V=(st['Z']-o['noise_zero'])/o['noise_scale']; h=float(sys.argv[2]) if len(sys.argv)>2 else 30
for a,q,v in ((ax[0],V,(-4,8)),(ax[1],st['raw'],np.percentile(st['raw'][st['rw']>0],[5,99]))):
    a.imshow(q,origin='lower',extent=e,cmap='gray',vmin=v[0],vmax=v[1],interpolation='nearest'); a.set_xlim(h,-h); a.set_ylim(-h,h); a.add_patch(plt.Circle((0,0),2.5,fill=0,color='r',lw=.8))
plt.tight_layout(); plt.savefig(f'{n}.png',dpi=55)

import numpy as np, sys, glob, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
name=sys.argv[1]; F=sorted(glob.glob('cut/%s_*.npz'%name)); M={r['exp']:r for r in json.load(open(name+'_meas.json')) if 'sn' in r}
n=len(F); fig,ax=plt.subplots(2,n,figsize=(1.9*n,4.2))
for i,f in enumerate(F):
    d=np.load(f); e=f.split(name+'_')[1][:-4]; r=M.get(e,{})
    for k,(im,t) in enumerate([(d['sn'],'%s %s\nS/N %.1f'%(e[4:],r.get('filt',''),r.get('sn',0))),(np.max(d['oth'],0) if len(d['oth']) else np.zeros((81,81)),'other nights, max of %d'%len(d['oth']))]):
        a=ax[k,i]; a.imshow(im,origin='lower',cmap='gray_r',vmin=-3,vmax=10); a.plot([40],[40],'o',mfc='none',mec='r',ms=14,mew=0.8); a.set_title(t,fontsize=7); a.set_xticks([]); a.set_yticks([])
plt.tight_layout(); plt.savefig(name+'_cutouts.png',dpi=75); print('ok',n)

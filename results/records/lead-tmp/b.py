import sys,json,numpy as np;sys.path.insert(0,'.')
from search import stack,vet,clean
F=stack.Field('data/s0019_1_2','fast')
N=F.N[:,512:1536:3,512:1536:3].astype('f4')/clean.UN;D=F.D[:,512:1536:3,512:1536:3].astype('f4')/clean.UD
z=N/np.sqrt(np.maximum(D,.02));z[D<.1]=np.nan
sd=np.array([1.4826*np.nanmedian(abs(a)) if np.isfinite(a).any() else 0 for a in z]); w=D.mean((1,2)); tail=np.nanmean(abs(z)>4,axis=(1,2))
print('sd pct',np.percentile(sd,[1,10,50,90,99,100]).round(2)); 
for k in np.argsort(-tail)[:14]: print(k,round(F.t[k],3),'sd',sd[k].round(2),'tail',tail[k].round(4),'w',w[k].round(2),F.meta['bins'][k]['n'],round(F.meta['bins'][k]['bg'],1),round(F.meta['bins'][k]['noise'],2))
r=json.load(open('results/part-gates/s0019_1_2.json'))
for h in r['peaks']['fwd'][:3]:
  v,(q,Ns,Ds,S)=vet.numbers(F,h); c=vet.R; n,d=Ns[:,c,c],Ds[:,c,c]; zz=n/np.sqrt(np.maximum(d,.05)); 
  ok=tail<.003; print(h['x'],'raw',n.sum()/np.sqrt(d.sum()),'without',(~ok).sum(),'bad bins',n[ok].sum()/np.sqrt(d[ok].sum()),'clip3',np.sum(np.clip(zz,-3,3)*np.sqrt(d))/np.sqrt(d.sum()))

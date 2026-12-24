import sys,json,numpy as np;sys.path.insert(0,'.')
from search import stack,cuts,clean,geom
F=stack.Field('data/s0023_1_2','slow')
P=json.load(open('data/s0023_1_2/peaks_slow_fwd.json'))
H=[h for v in P.values() for h in v['hits']]
for h in sorted(H,key=lambda h:-h['z'])[:6]: print(round(h['x']),round(h['y']),round(h['vx'],2),round(h['vy'],2),round(h['z'],1),h['delta'],h['seg'],h['segd'],{k:(round(v,1) if isinstance(v,float) else v) for k,v in cuts.stats(h).items()})
t=P['768_0'];print({k:t[k] for k in t if k!='hits'},len(t['hits']))
J=json.load(open('known/s0023_c1_ccd2.json'));o=[q for q in J if 'Makemake' in q['name']][0];tr=np.array(o['track'])
x,y=[np.interp(F.t,tr[:,0],tr[:,i]) for i in (1,2)]
a,b,z=stack.score(F,x[None],y[None]);print('true',z,(a/np.sqrt(b)).round(1),b.round(1))
k=np.argmin(abs(F.t-F.tref));
for i in range(0,len(F.t),12): print(round(F.t[i],2),F.N[i,int(round(y[i]))-1:int(round(y[i]))+2,int(round(x[i]))-3:int(round(x[i]))+4].tolist(),F.D[i,int(round(y[i])),int(round(x[i]))])

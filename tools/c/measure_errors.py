"""How far recovered injections are from the truth, S19 1-2 (run from a folder that holds search/ and data/)."""
import json,numpy as np
from search import geom,cuts
from search.stack import Field
d='data/s0019_1_2';F=Field(d,'fast','_inj');I=json.load(open(d+'/inj_fast.json'));P=json.load(open(d+'/peaks_fast_inj_fwd.json'))
H=[h for v in P.values() for h in v['hits'] if h['z']>=6 and cuts.good(h)]
A=np.array([[h['x'],h['y'],h['vx'],h['vy'],h['z']] for h in H]);b=F.meta['bins'];tr=(b[0]['btjd']+b[-1]['btjd'])/2
out=[]
for o in I:
    if o['frac']<.7: continue
    k=(np.hypot(A[:,0]-o['x'],A[:,1]-o['y'])<5)&(np.hypot(A[:,2]-o['vx'],A[:,3]-o['vy'])<.8)
    if not k.any(): continue
    j=np.where(k)[0][A[k,4].argmax()];h=H[j]
    q=geom.Tile(F.w,h['tx']+128,h['ty']+128,F.t,F.obs,F.tref).path(h['delta'],h['va'],h['vb'])+[h['x'],h['y']]
    assert np.abs(q[[0,-1]]-h['ends']).max()<.1
    p=geom.Tile(F.w,o['x'],o['y'],F.t,F.obs,tr).path(o['delta'],o['va'],o['vb'],vr=o['vr'])+[o['x'],o['y']]
    e=q-p;x=F.t-F.t.mean();s=(e*x[:,None]).sum(0)/(x@x);out.append([h['z'],*e.mean(0),*s,np.sqrt(((e-e.mean(0)-x[:,None]*s)**2).sum(1).mean()),np.log(h['delta']/o['delta'])])
O=np.array(out);print(len(I),'injected',len(O),'matched, px=21 arcsec')
for lo,hi in((6,7.5),(7.5,9),(9,12),(12,20),(20,60)):
    k=(O[:,0]>=lo)&(O[:,0]<hi);Q=O[k];
    if k.sum()<4: continue
    print(f'z {lo}-{hi} n {k.sum()}: position error per axis arcsec 68% {np.percentile(abs(Q[:,1:3]),68)*21:.1f} 95% {np.percentile(abs(Q[:,1:3]),95)*21:.1f}; rate arcsec/d 68% {np.percentile(abs(Q[:,3:5]),68)*21:.2f} 95% {np.percentile(abs(Q[:,3:5]),95)*21:.2f}; curve rms px {np.median(Q[:,5]):.2f}; ln dist 68% {np.percentile(abs(Q[:,6]),68):.2f}')

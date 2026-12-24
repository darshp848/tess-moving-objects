"""Rule C3 (a): the CFHT z frames of 13 and 14 December 2009 at the places of n1_orbit4."""
import re
s=open('/home/user/tess-moving-objects/results/followup/code/n1/c2.py').read().split('def main():')[0].replace('n1_orbit3','n1_orbit4').replace("{13:[1147813,1147814,1147815,1147816,1147817],14:[1148015,1148016,1148017,1148018,1148019]}","{13:list(range(1147808,1147813)),14:list(range(1148020,1148025))}"); exec(s)
x_,c_,ep=load(of); M={}; c=GE**2+GN**2<=.5**2
for n,ids in NI.items():
    t=[FR[i]['mjd'] for i in ids]; r,d=sky(x_[None],ep,t+[np.mean(t)],'cfht',8.); sig=float(np.median([FR[i]['sig'] for i in ids])); A=sn_map(np.nanmedian(np.array([onto(FR[i],r[k,0],d[k,0]) for k,i in enumerate(ids)]),0),sig); o=[i for m,k in NI.items() if m!=n for i in k]; O=sn_map(np.nanmedian(np.array([onto(FR[i],r[-1,0],d[-1,0]) for i in o]),0),sig)[0]; k=np.unravel_index(np.where(c,A[0],-9).argmax(),c.shape); rng=np.random.default_rng(13); sh=[]
    for _ in range(50): a=rng.uniform(0,2*np.pi); q=rng.uniform(15,60); sh.append(np.where((GE-q*np.cos(a))**2+(GN-q*np.sin(a))**2<=.25,A[0],-9).max())
    print('night',n,'z place %.5f %+.5f'%(r[-1,0],d[-1,0]),'S/N %.1f at E %.1f N %.1f'%(A[0][k],GE[k],GN[k]),'z mag %.2f'%(30-2.5*np.log10(max(A[1][k],1e-9))),'depth5 %.2f'%(30-2.5*np.log10(5*A[2])),'other night there %.1f'%np.where(c,O,-9).max(),'shifted places with S/N>=5:',sum(v>=5 for v in sh),'of 50')

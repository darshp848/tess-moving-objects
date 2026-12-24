import sys,numpy as np,math; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3')
import lco,night
I=lco.load(); 
for im in I: im['scale']=.3895; night.prepare(im,.3895,0)
I=[im for im in I if 'S' in im]; T=night.ps1(round(I[0]['place'][0],2),round(I[0]['place'][1],2)); ra0,de0=I[0]['place']; print(len(I),len(T))
# known faint stars: measured flux / expected flux, and S/N scale, static stack at each star
E,N=night.off(ra0,de0,T[:,0],T[:,1]); x,y=night.topix(I[0],T[:,0],T[:,1]); k=(x>80)&(x<1390)&(y>80)&(y<1720)&(T[:,4]>20.0)&(T[:,4]<22.); print(k.sum())
for t in T[k][np.argsort(T[k][:,4])][:40]:
    st=night.stack(I,half=12.,fixed=(t[0],t[1])); n=st['n']; A=st['A'][n-2:n+3,n-2:n+3].max(); m=21.8+I[0]['dm']-2.5*np.log10(max(A,.01)); print('i %.2f measured %.2f white S/N %.1f'%(t[4],m,st['Z'][n-2:n+3,n-2:n+3].max()))
st=night.stack(I,half=40.); 
np.save('lco_raw.npy',st['raw']); r=st['raw']; n=st['n']
# column profile through the place, averaged over N -10..10 (excluding +-2)
for w in (4,10,20):
    s=[r[(abs(st['ax'])<w)&(abs(st['ax'])>1.5)][:,n+i-1:n+i+2].mean() for i in range(-24,25,3)]; print(w,np.round(s,3))
print('peak per grid pixel expected',10**0*sum(p['S']*p['S']/p['sd']**2/(2*np.pi*p['sg']**2) for p in st['per'])/ (sum(p['S']**2/p['sd']**2 for p in st['per'])))
print('box at place',np.round(r[n-8:n+9:4,n-8:n+9:4],3))

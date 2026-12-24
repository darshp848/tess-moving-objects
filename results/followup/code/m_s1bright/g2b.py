"""TEST G2, step 2: sum over the images for each constant offset; control with a wrong shift per image."""
import json,glob; from orb import *; from scipy.ndimage import maximum_filter
fs=sorted(glob.glob(D+'out/g2_*.npz')); M=[np.load(f)['m'] for f in fs]; print(len(M),'images'); e=np.arange(370,-370.1,-.5); n=np.arange(-85,85.1,.5)
C=[np.clip(m,-2,6) for m in M]; iE=np.where(abs(e)<=300)[0]; iN=np.where(abs(n)<=60)[0]
def stack(sh):
    s=np.zeros((len(iN),len(iE)),'f4'); c=np.zeros_like(s)
    for m,(a,b) in zip(C,sh): q=m[iN[0]+b:iN[-1]+b+1,iE[0]+a:iE[-1]+a+1]; g=np.isfinite(q); s+=np.where(g,q,0); c+=g
    return s,c
s,c=stack([(0,0)]*len(C)); EE,NN=np.meshgrid(e[iE],n[iN]); near=np.hypot(EE-1.7,NN+4.4)<1.5; v=s[near].max(); j=np.argmax(np.where(near,s,-99)); print('found offset: sum %.1f from %d images at E %.1f N %.1f'%(v,c.ravel()[j],EE.ravel()[j],NN.ravel()[j]))
pk=(s==maximum_filter(s,7))&(np.hypot(EE-1.7,NN+4.4)>4); o=np.argsort(np.where(pk,s,-99).ravel())[::-1][:6]; print('next offsets:',[(round(float(s.ravel()[i]),1),float(EE.ravel()[i]),float(NN.ravel()[i]),int(c.ravel()[i])) for i in o]); print('offsets on the grid',s.size,'median sum %.1f'%np.median(s))
rng=np.random.default_rng(9); B=[]
for _ in range(200):
    t,_c=stack([(int(rng.integers(-120,121)),int(rng.integers(-40,41))) for _ in C]); B.append(float(t.max()))
B=np.sort(B); print('control, wrong shift per image, 200 times: highest sum anywhere: median %.1f, largest five'%np.median(B),B[-5:].round(1),'| as high as the found one:',int((B>=v).sum()))

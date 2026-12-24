import ap; ap.MK=(1.,1.25)
from mf import *
M=[(None,A,s,E,N) for A,s,E,N,F in pickle.load(open(SC/'rw.pkl','rb'))]
s=open(SC/'m9.py').read(); a=s.index("    J=[(a,b)"); b=s.index("    v=best(0,0)"); exec('\n'.join(l[4:] for l in s[a:b].split('\n')))
v=best(0,0); rng=np.random.default_rng(6); c=[]; t=0
while len(c)<300 and t<2000:
    t+=1; r_,b_=rng.uniform(20,80),rng.uniform(0,2*np.pi); z=best(r_*np.cos(b_),r_*np.sin(b_))[0]
    if z>-8: c.append(z)
c=np.array(c); print('S/N',v[0].round(1),'A',v[1].round(2),'+-',v[2].round(2),'p',round((1+(c>=v[0]).sum())/(1+len(c)),4),'99%',np.percentile(c,99).round(1),'expected S/N',round(.27/s0,1),'offset',M[0][3][v[3]]+v[4],M[0][4][v[3]]+v[5],'n',len(c))

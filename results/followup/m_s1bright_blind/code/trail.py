from ana import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
p=pickle.load(open('p_c4d_170912_015544.pkl','rb')); q=pickle.load(open('p_c4d_170924_235635.pkl','rb')); f,ax=plt.subplots(1,2,figsize=(13,6.5)); P=setpos()
for a,x,i in((ax[0],p,2),(ax[1],q,5)):
    a.imshow(x['A'][::2,::2],origin='lower',vmin=-3,vmax=8,cmap='gray_r',extent=(-110,110,-110,110)); a.plot(P[:,i,0],P[:,i,1],'o',mfc='none',mec='tab:blue',ms=9); [a.text(P[s,i,0]+3,P[s,i,1]+3,str(s),color='tab:red',fontsize=8) for s in range(25)]; a.set_title(KS[i])
f.savefig('trail.png',dpi=60)

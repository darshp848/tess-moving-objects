import pickle,sys,numpy as np; sys.path.insert(0,'.'); import night
from scipy.ndimage import maximum_filter
for n in sys.argv[1:]:
    Z,den,ax,o=pickle.load(open(f'/tmp/claude-0/s/710951617327/scratchpad/df_p4_{n}.pkl','rb')); V=(Z-o['zero'])/o['scale']; md=np.median(den[den>0]); pk=(V==maximum_filter(V,9))&(V>=4.5)&(den>.5*md); J,I=np.where(pk)
    L=night.hunt; import ps1nights_lib as PL; PL.setup('p4','../../results/archive/peak4_orbit.json'); a,d,C,dm=night.place(o['jd_mid'],'F51'); T=night.ps1(round(a,2),round(d,2)); import meas; G=meas.gaia(round(a,2),round(d,2),.18); E,N=night.off(a,d,G[:,0],G[:,1])
    print(n,o['utc'][:10],'peaks>=4.5:',len(J),'target share %.2f'%o['share'])
    for j,i in sorted(zip(J,I),key=lambda q:-V[q[0],q[1]])[:14]:
        r=np.hypot(E-ax[i],N-ax[j]); k=np.argsort(r)[:2]; print('   S/N %.1f E %.1f N %.1f den/med %.2f'%(V[j,i],ax[i],ax[j],den[j,i]/md),'nearest Gaia',[(round(float(r[q]),1),round(float(G[q,4]),1)) for q in k])

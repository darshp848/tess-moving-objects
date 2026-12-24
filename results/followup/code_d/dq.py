import sys; sys.argv=['x']; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_d')
from decam import *
from scipy.ndimage import label,find_objects
h,S=pickle.load(open(D0/'orbit.pkl','rb')); C=orbits(S,20000,5,.05)
for n,e in EXP:
    d=sel(n,'ooi'); q=sel(n,'ood').data.astype(int); w=WCS(d.header); t=d.header['MJD-OBS']+e/2/86400; print(n,dict(zip(*[v.tolist() for v in np.unique(q,return_counts=True)])))
    ra,de,_,_=C.middle(t,'decam'); E,N=f.offsets(C.at(t,'decam'),ra,de); x,y=w.all_world2pix(ra+E/3600/.9796,de+N/3600,0); reg=np.zeros(q.shape,bool); reg[np.rint(y).astype(int),np.rint(x).astype(int)]=1; reg=maximum_filter(reg,13)
    print(' in region',reg.sum(),dict(zip(*[v.tolist() for v in np.unique(q[reg],return_counts=True)])))
    a=d.data-np.median(d.data); L,k=label((q>0)&(q!=2)); ob=find_objects(L)
    for i in np.unique(L[reg]):
        if i==0: continue
        s=ob[i-1]; m=L[s]==i; print('   blob',s[1].start,s[1].stop,s[0].start,s[0].stop,'pixels',m.sum(),'codes',np.unique(q[s][m]).tolist(),'counts',round(float(a[s][m].sum())),'mag',round(float(d.header['MAGZERO']-2.5*np.log10(max(a[s][m].sum(),1))),2),'peak',round(float(a[s][m].max())))
print([ (k,v) for k,v in sel(EXP[0][0],'ood').header.items() if 'DQ' in k or 'dq' in str(v).lower()][:10])

from env import *
from search.clib import direct
from search import joint
h1,S=pickle.load(open(SC/'orbit_h.pkl','rb')); h2=json.load(open(SC/'hit37.json')); p=S['chain'][S['chain_z'].argmax()][None]
F1=stack.Field(D,'fast'); F2=stack.Field(SC/'s0037_1_2','fast'); P1=orbit.Model(F1,h1['x'],h1['y']).path(p)[0]; P2=joint.Far(F2,h2,S['frame']).path(p)[0]
for sec,F,P,u,kn in ((11,F1,P1,.9165,'s0011_c1_ccd4'),(37,F2,P2,.78,'s0037_c1_ccd2')):
    x,y=P[:,0],P[:,1]; print('Sector',sec,'x',x[0].round(),x[-1].round(),'output edge crossed at BTJD',[round(float(np.interp(0,(x-512*k)*np.sign(x[-1]-x[0]),F.t)),2) for k in (1,2,3) if min(x)<512*k<max(x)],'own signal',end=' ')
    g=(x//512).astype(int); 
    def z(X,Y,k=slice(None)): a,b=direct(F.N,F.D,X[None],Y[None],np.zeros(len(F.t),'i4'),1,clean.UN,clean.UD); return float(a[0,0]/np.sqrt(max(b[0,0],1e-3))/u)
    print(round(z(x,y),1)); near=np.interp
    for o in range(4):
        c=x%512+512*o; m=511-x%512+512*o
        print('   output',o,'columns',512*o,'to',512*o+511,'copied',round(z(c,y),1),'mirrored',round(z(m,y),1),'| best within 2 px',round(max(z(c+i,y+j) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2)),1),round(max(z(m+i,y+j) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2)),1))
    # each output part alone
    for o in np.unique(g):
        q=np.where(g==o)[0]; a,b=direct(F.N[q],F.D[q],x[None,q],y[None,q],np.zeros(len(q),'i4'),1,clean.UN,clean.UD); print('   part on output',o,'bins',len(q),'S/N',round(float(a[0,0]/np.sqrt(b[0,0])/u),1))
    K=json.load(open(f'/home/user/tess-moving-objects/known/{kn}.json')); K=K if isinstance(K,list) else K.get('objects',list(K.values())[0]); br=sorted([o for o in K if o['V']<15 and o.get('x') is not None],key=lambda o:o['V'])[:8]; print('   brightest known movers on the chip',[(o['name'],round(o['V'],1),round(o['x']),round(o['y']),round(o['rate_px_day'],1)) for o in br]); sl=[(o['name'],round(o['V'],1),round(o['x']),round(o['y']),round(o['rate_px_day'],1)) for o in K if o.get('x') is not None and abs(o['y']-np.median(y))<25 and o['rate_px_day']<20]; print('   known movers slower than 20 px/day on the same rows',sl[:8])

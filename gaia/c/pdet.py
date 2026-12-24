import sys;sys.path.insert(0,'code')
from anchor import *
O='/home/user/tess-moving-objects/gaia/c/'
q,s=prep(['b1','b2']);c=q[(q.fr>.02)&(q.fr<.90)]
print('row average incl. edges',q[(q.Gp<19.5)].det.mean(),c[c.Gp<19.5].det.mean())
g=np.arange(12,21.31,.05);cols={}
for a,b,n in((1000,1284,'P1'),(1284,1454,'P2'),(1454,3760,'P3'),(3760,9200,'P4')):
    for F in(0,1):
        z=c[(c.rev>=a)&(c.rev<b)&(c.fov==F)]
        if n=='P2':
            print(n,F+1,len(z),'G>19.7:',z[z.Gp>19.7].det.agg(['size','mean']).round(3).tolist());cols[f'{n}f{F+1}']=np.where(g<20.95,.985,0);continue
        r=fit(z);print(n,F+1,len(z),np.round(r,3));t=z.groupby(pd.cut(z.Gp,[19.5,20,20.2,20.4,20.6,20.8,21,21.3]),observed=True)
        m=r[2]/(1+np.exp((z.Gp-r[0])/r[1]));print('  obs',t.det.mean().round(2).tolist(),'\n  mod',m.groupby(pd.cut(z.Gp,[19.5,20,20.2,20.4,20.6,20.8,21,21.3]),observed=True).mean().round(2).tolist(),t.size().tolist())
        cols[f'{n}f{F+1}']=r[2]/(1+np.exp((g-r[0])/r[1]))*np.where(g>21,.4,1)*(g<=21.2)
E=.96
hd='Session C, 11:00 UTC. Chance of a log row per crossing of CCD rows 1-7; CCD edges and gaps included (0.96); reduce.py losses NOT included. g = calm G of the object on the on-board scale of field-average; transit scatter already included. P1: OBMT rev under 1284, P2: 1284-1454, P3: 1454-3760, P4: 3760 and later; f1/f2 field of view\ng,'+','.join(cols)
np.savetxt(O+'pdet.csv',np.c_[tuple([g]+[v*E for v in cols.values()])],fmt='%.4f',delimiter=',',header=hd)

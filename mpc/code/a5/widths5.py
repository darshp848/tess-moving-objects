"""Widths again after a fault in m5.width was removed (it took the lowest chi-square anywhere up to k 2.6, where the shape fits the sky)."""
import glob; from m5 import *; from concurrent.futures import ProcessPoolExecutor as PP
def one(p):
    m=json.load(open(p)); F=load(m['id']); P,*_=build(F); w=width(F,P,m['x'],m['y']); E,*_=empty(F,P,m['x'],m['y'],60); wi=[]
    for a,b in E[:40]: d,_,X,Y=F.cut(a,b); wi.append(width(F,P,a,b,d=d+np.clip(P.at(a-X,b-Y),0,None)*m['flux']))
    return p,w,float(np.median(wi)),float(rob(np.array(wi))),float(np.mean((np.array(wi)<.7)|(np.array(wi)>1.5)))
if __name__=='__main__':
    with PP(2) as x:
        for p,w,a,b,c in x.map(one,sorted(glob.glob(S5+'meas_*.json'))): m=json.load(open(p)); m.setdefault('width_old',m['width']); m['width']=w; m['width_inj']=(a,b); m['width_lost']=c; json.dump(m,open(p,'w'),indent=1); print(m['image'],'old %.2f now %.2f copies %.2f+-%.2f outside the rule %.2f'%(m['width_old'],w,a,b,c),flush=True)

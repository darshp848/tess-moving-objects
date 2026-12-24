import sys;sys.path.insert(0,'code')
from fit import *
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    d=load(sys.argv[1:]);q=d[d.seen&d.obs&d.good&(d.kind!='comet')&(d.pch<.02)&(d.V<22)].copy();q['rev']=q.ob/21600e9
    top=np.where(q.fov==0,.2755,.4062);u=(top-q.ac)/.0990;f=u-np.floor(u);q['clean']=(u>.02)&(u<6.94)&(f>.02)&(f<.94)
    S={'all':q,'clean':q[q.clean]}
    for a,b in((1000,2500),(2500,4500),(4500,6500),(6500,9200)):S[f'clean rev {a}-{b}']=q[q.clean&(q.rev>=a)&(q.rev<b)]
    for a,b in((-1,0),(0,3),(3,300)):S[f'clean nbg {a+1}-{b}']=q[q.clean&(q.nbg>a)&(q.nbg<=b)]
    for a,b in((0,3),(3,8),(8,40)):S[f'clean rate {a}-{b}']=q[q.clean&(q.rate>a)&(q.rate<=b)]
    with ProcessPoolExecutor(4) as ex:
        R=pd.DataFrame(dict(zip(S,ex.map(fit,S.values())))).T;print(R.round(3).to_string());R.round(4).to_csv('fits.csv')

from fit3 import *
MA=(57089.14635,113.977311,5.203092,.12)
if __name__=='__main__':
    t0=Time('2015-03-08T03:27:51').mjd+75/86400
    A=(t0,113.982680-19.25/3600/.99588,5.201425+6.0/3600,.12); B=(t0,113.982680-7.5/3600/.99588,5.201425+1.0/3600,.15); st=pickle.load(open(D+'fit3.pkl','rb'))[1]
    for n,x in (('A',A),('B',B)):
        o,data=fit([x]+P3,True,n=4,starts=st); print('==',n,x); s=report(o[0],data,9); pickle.dump((o[0],s),open(D+f'fit4{n}.pkl','wb'))

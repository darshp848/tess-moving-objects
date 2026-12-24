from d0 import *; import pix; pix.D='/root/work/fu9/img/'
S=pickle.load(open(D9+'cloud.pkl','rb')); T=[('c4d_190126_080828',58509.3399,'z'),('c4d_190128_035636',58511.1645,'r'),('c4d_190129_024956',58512.1182,'r'),('c4d_190129_025055',58512.1189,'r'),('c4d_190216_023302',58530.1068,'i'),('c4d_190223_050929',58537.2152,'z'),('c4d_190223_051043',58537.2161,'z'),('c4d_190223_054222',58537.2381,'z'),('c4d_190223_054347',58537.2390,'z'),('c4d_190606_230807',58640.9645,'g')]
if __name__=='__main__':
    P=c.places(S,[T0(t[1]) for t in T],l.site)
    for t,(ra,de) in zip(T,P):
        a,d=np.median(ra),np.median(de); cd=np.cos(np.radians(d)); w=np.sqrt(np.linalg.eigvalsh(np.cov(np.array([(ra-a)*cd,de-d])*3600))); L=pix.lst(a,d); q=A.decam_sec(t[0]); m=[(i,v) for i,v in L.items() if A.decam_sec(i)[0]==q[0] and abs(A.decam_sec(i)[1]-q[1])<4]
        print(t[0],t[2],'RA %.5f Dec %.5f 1 sigma %.1f x %.1f'%(a,d,w[1],w[0]),'viewer:',m[0][1] if m else None,'others',sorted(i[4:10]+v[2] for i,v in L.items()),flush=True)

from rule2 import *
f=np.load('j44.npy')[:300]; o=[]
half=200
for lo,hi in ((-46,-16.5),(16.5,34),(55,69)): o+=setup(lo,hi,half)
def go(o,f,half,amp=.36):
    S0=np.array([q[2] for q in o]); A=np.array([q[3] for q in o]); B=np.array([q[4] for q in o]); s=sky(f,[q[1] for q in o],4.); cd=np.cos(np.radians(S0[:,1]))[:,None]; DX=(s[:,0]-S0[:,:1])*cd*3600; DY=(s[:,1]-S0[:,1:])*3600; I=np.arange(len(o))[:,None]
    def z(cx,cy,wh=slice(None)):
        b=(-9,)
        for u_ in (-2,-1,0,1,2):
            for v_ in (-2,-1,0,1,2):
                X=np.rint(DX+cx+u_+half).astype(int);Y=np.rint(DY+cy+v_+half).astype(int); ok=(X>=0)&(X<=2*half)&(Y>=0)&(Y<=2*half); X=np.clip(X,0,2*half);Y=np.clip(Y,0,2*half); p=(A[I,Y,X]*ok)[wh].sum(0);q=(B[I,Y,X]*ok)[wh].sum(0); r=p/np.sqrt(np.maximum(q,1e-9)); k=r.argmax()
                if r[k]>b[0]: b=(r[k],u_,v_,p[k]/max(q[k],1e-9),q[k],k)
        return b
    t=z(0,0); c=[]; pa=np.radians(62)
    for perp in (-105,-80,-60,-45,45,60,80,105):
        for par in (-60,-36,-12,12,36,60): c.append(z(perp*np.cos(pa)+par*np.sin(pa),-perp*np.sin(pa)+par*np.cos(pa))[0])
    print('images',len(o),'offset range from reference',np.abs(DX).max().round(),np.abs(DY).max().round(),'S/N %.2f at %d %d amp %.2f; controls max %.2f median %.2f; expected %.1f'%(t[0],t[1],t[2],t[3],max(c),np.median(c),amp*np.sqrt(t[4]))); return z
if __name__=='__main__':
    z=go(o,f,half); d=np.array([q[0]['day'] for q in o])
    for n,w_ in (('A',d<0),('B',(d>0)&(d<50)),('C',d>50)): print(n,'%.2f'%z(0,0,w_)[0])

"""Sub-pixel places of the C2 source, and the leave-one-out test. c2pos.py WORK"""
from c2 import *
P=pickle.load(open(W+'/c2.pkl','rb')); out=[]
def peak(M,e0,n0,r=5):
    a,b=np.argmin(abs(g-n0)),np.argmin(abs(g-e0)); s=M[a-r:a+r+1,b-r:b+r+1]; k=np.unravel_index(s.argmax(),s.shape); a,b=a-r+k[0],b-r+k[1]; q=M[a-1:a+2,b-1:b+2]; f=lambda l,c,h:.5*(l-h)/(l-2*c+h); return g[b]+ST*f(q[1,0],q[1,1],q[1,2]),g[a]+ST*f(q[0,1],q[1,1],q[2,1]),float(M[a,b])
for n in (13,14):
    p=P[n]; e,k,s=peak(p['S'],21.,21.7); c=np.cos(np.radians(p['dec'])); each=[peak(m,e,k) for m in p['each']]; ra,de=p['ra']+e/3600/c,p['dec']+k/3600; out.append(dict(mjd=p['t'],site='cfht',ra=ra,dec=de,err=.1,sn=s)); print(n,Time(p['t'],format='mjd').iso[:19],'%.6f %+.6f'%(ra,de),'offset',round(e,2),round(k,2),'S/N',round(s,1),'frames in the moving grid (E,N,S/N)',[(round(a,2),round(b,2),round(v,1)) for a,b,v in each])
json.dump(out,open(W+'/pts2009.json','w'),indent=1); json.dump(out[:1],open(W+'/pts13.json','w')); json.dump(out[1:],open(W+'/pts14.json','w'))

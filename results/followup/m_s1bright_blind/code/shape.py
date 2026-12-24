# which side is the spread-out light on: sectors of the stack centred on the places measured in place2.py, median over images clipped, star stack removed
from ana import *
J=json.load(open('place2.json')); L=json.load(open('lists.json')); gg=np.arange(-8,8.01,.2); GU,GV=np.meshgrid(gg,gg); rr=np.hypot(GU,GV); pa=np.degrees(np.arctan2(GU,GV))%360; T_=[];W_=[];Pp=[]
use=[i for i in range(10) if KS[i] not in('c4d_170924_235635','c4d_171017_020708')]
for i in use:
    k=KS[i]; p=pickle.load(open(f'p_{k}.pkl','rb')); I=p['sci'][0]; r=J['rows'][i]; u=(r['place2'][0]-L[k]['ra'])*np.cos(np.radians(L[k]['de']))*3600; v=(r['place2'][1]-L[k]['de'])*3600
    dd=I.sky(I.raw); bad=~np.isfinite(dd)|I.crays(dd); xy=I.bwd((GU+u).ravel(),(GV+v).ravel()); g=lambda M:map_coordinates(M,[xy[:,1],xy[:,0]],order=1).reshape(GU.shape); a=g(np.where(bad,0,dd))*I.sc; f=g((~bad).astype(float))>.9; x0,y0=I.bwd([u],[v])[0]; P=map_coordinates(I.psf,[xy[:,1].reshape(GU.shape)-y0+R0,xy[:,0].reshape(GU.shape)-x0+R0],order=3); ref=22.5
    fl=10**(-.4*(r['mag_point_diff']-22.5)); T_.append(np.where(f,a/fl,np.nan)); Pp.append(P); W_.append((fl/(I.sig*I.sc))**2)
T_=np.array(T_);W=np.array(W_)[:,None,None]; w=np.where(np.isfinite(T_),W,0); S=np.nansum(np.nan_to_num(T_)*w,0)/w.sum(0); P=(np.array(Pp)*W).sum(0)/W.sum(); core=(S*(rr<1)).sum()/(P*(rr<1)).sum(); Rz=S-core*P; sg=1.4826*np.median(abs(S[(rr>5.5)&(rr<7)]-np.median(S[(rr>5.5)&(rr<7)])))*PX/.2*1.2; bg=np.median(S[(rr>6)&(rr<8)&(GU>-5.5)])
o=[]
for a in range(0,360,45):
    q=(rr>1.2)&(rr<4.5)&(abs((pa-a+180)%360-180)<22.5); o.append((a,round(float((Rz[q]-bg).sum()/core/1),3),round(float((Rz[q]-bg).sum()/(sg*np.sqrt(q.sum()))),1)))
print('sector centre (E of N), light beyond the star shape 1.2-4.5 arcsec as part of core flux, S/N'); print(o)
q=(rr>1.2)&(rr<4.5); X=(Rz-bg)*q; print('centre of the extra light E,N',round(float((X*GU).sum()/X.sum()),2),round(float((X*GV).sum()/X.sum()),2),'PA',round(float(np.degrees(np.arctan2((X*GU).sum(),(X*GV).sum()))%360)),'extra/core',round(float(X.sum()/core),2),'S/N',round(float(X.sum()/(sg*np.sqrt(q.sum()))),1))
np.savez('stack2.npz',S=S,P=P*core,R=Rz); json.dump(dict(sectors=o,images=[KS[i] for i in use]),open('shape.json','w'))

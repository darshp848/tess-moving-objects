import json,sys,numpy as np
K=json.load(open(sys.argv[1])); x,y,vx,vy,tm=map(float,sys.argv[2:7]); o=[]
for k in K:
    dt=tm-k['btjd_mid']; X=k['x']+k['vx']*dt; Y=k['y']+k['vy']*dt; r=np.hypot(X-x,Y-y); dv=np.hypot(k['vx']-vx,k['vy']-vy)
    if (dv<2.5 and r<60) or r<6: o.append((round(float(r),1),round(float(dv),1),k['name'],k['V'],k['r_au']))
print(sorted(o)[:15])

import gzip,numpy as np,collections
T=collections.defaultdict(list)
with gzip.open('/home/user/data/mpc/itf.txt.gz','rt',encoding='latin1') as f:
    for l in f:
        if l[15:25]=='2025 12 19' or l[15:25]=='2025 12 20' or l[15:25]=='2025 12 18':
            try: T[l[5:12],l[77:80]].append((int(l[23:25])+float('0'+l[25:32].strip()),15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600),int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600,l[44]))
            except ValueError: pass
n=m=0
for k,v in T.items():
    v=np.array([x[:3] for x in v if x[3]=='+'])
    if len(v)<2 or not(142<v[0,1]<162 and 14<v[0,2]<25): continue
    n+=1; t=v[:,0]-v[:,0].mean(); 
    if np.ptp(t)<1e-3: continue
    a=np.polyfit(t,v[:,1],1)[0]*3600*.944; b=np.polyfit(t,v[:,2],1)[0]*3600; m+=np.hypot(a+38,b-74)<25
print('tracklets in 200 sq deg around it on 3 nights',n,'with speed within 25"/day',m,'expected by chance in a 3.9x0.06 arcmin region',m/(20*.944*11*3600)*3.9*.06)

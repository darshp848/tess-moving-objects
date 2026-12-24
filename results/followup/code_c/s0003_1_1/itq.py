import sys,pickle; from pk import *
C=np.load(W+'cloudQ2.npy'); T=np.arange(2455500.5,2460700.5,2.); sel=C[:150]; s=sky(sel,[(t,geo(t)) for t in T]); m=s.mean(2); u=link.unit(m[:,0],m[:,1]); sp=np.array([np.percentile(np.degrees(np.arccos(np.clip(link.unit(s[i,0],s[i,1])@u[i],-1,1))),95) for i in range(len(T))]); ok=sp<1.0; print('dates with spread under 1 deg',Time(T[ok][0],format='jd').iso[:10],Time(T[ok][-1],format='jd').iso[:10]); R={}; dj={}
for l in gzip.open('/home/user/work/kd/mpc/itf.txt.gz','rt',encoding='latin1'):
    try:
        de=int(l[45:47])
        if not 13<=de<=20 or l[44]!='-': continue
        ra=(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600)*15
        if not 5<ra<30: continue
        de=-(de+int(l[48:50])/60+float(l[51:56])/3600); k=l[15:25]
        if k not in dj: dj[k]=Time(k.replace(' ','-')).jd
        t=dj[k]+float('0'+l[25:32].strip()); 
        if not T[0]<t<T[-1]: continue
    except ValueError: continue
    i=int((t-T[0])//2)
    if ok[i] and abs(ra-m[i,0])<2.2 and abs(de-m[i,1])<2.2: R.setdefault((l[5:12],k),[]).append((t-2400000.5,ra,de,l[65:71].strip(),l[77:80]))
pickle.dump(R,open(W+'itq.pkl','wb')); print('tracklets in the wide box',len(R))

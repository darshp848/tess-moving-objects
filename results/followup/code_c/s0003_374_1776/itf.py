"""MPC isolated tracklet file along the predicted path. Streams the file."""
import gzip,sys; sys.path.insert(0,'/home/user/work/fu_slow/code'); from fit6 import *
z=np.load(orb.W+'fit2.npz'); T=np.arange(2453010.5,2461390.5,2.); s=orb.sky(np.r_[z['p'][None],draw(z['p'],z['C'],30)],[(t,orb.geo(t)) for t in T]); u=link.unit(s[:,0,0],s[:,1,0]); sp=np.array([np.degrees(np.arccos(np.clip(link.unit(s[i,0],s[i,1])@u[i],-1,1))).max()*3600 for i in range(len(T))])
rl,rh=s[:,0].min()/15-.1,s[:,0].max()/15+.1; dl,dh=s[:,1].min()-1,s[:,1].max()+1; n=0; H=[]
print('path RA h',rl,rh,'Dec',dl,dh,'spread max',sp.max().round(1),flush=True)
dj={}
for l in gzip.open('/home/user/work/kd/mpc/itf.txt.gz','rt',encoding='latin1'):
    try:
        ra=int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600
        if not rl<ra<rh: continue
        de=int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600; de=-de if l[44]=='-' else de
        if not dl<de<dh: continue
        k=l[15:25]
        if k not in dj: dj[k]=orb.Time(k.replace(' ','-')).jd
        t=dj[k]+float('0'+l[25:32].strip())
    except ValueError: continue
    if not T[0]<t<T[-1]: continue
    n+=1; i=int((t-T[0])//2); f=(t-T[i])/2; c=u[i]*(1-f)+u[i+1]*f; c/=np.linalg.norm(c); d=np.degrees(np.arccos(np.clip(link.unit(ra*15,de)@c,-1,1)))*3600
    if d<30+2*sp[i]: H.append((round(d,1),round(sp[i],1),l.strip()))
print('observations in the box',n,'near the path',len(H)); [print(h) for h in sorted(H)[:20]]

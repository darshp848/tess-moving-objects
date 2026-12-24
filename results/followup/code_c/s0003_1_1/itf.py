"""itf.py FIT NAME : MPC isolated tracklet file along the path (streamed), with a built-in test: 3 made-up lines on the path must be found."""
import sys; from pk import *
z=np.load(W+sys.argv[1]); NP=sys.argv[1].endswith('npy'); T=np.arange(2453010.5,2461390.5,2.); s=sky(z[:120][np.r_[np.argsort(els(z[:120])['r'])[60],np.arange(120)]] if NP else np.r_[z['p'][None],draw(z['p'],z['C'],25)],[(t,geo(t)) for t in T]); u=link.unit(s[:,0,0],s[:,1,0]); sp=np.array([np.degrees(np.arccos(np.clip(link.unit(s[i,0],s[i,1])@u[i],-1,1))).max()*3600 for i in range(len(T))])
a_=np.unwrap(np.radians(s[:,0,0])); print('path RA %.1f to %.1f deg, Dec %.1f to %.1f, largest spread %.0f arcsec'%(np.degrees(a_.min()),np.degrees(a_.max()),s[:,1].min(),s[:,1].max(),sp.max()),flush=True); H=[]; n=0; N=0; dj={}; last=''
def fake(i):
    t=Time(T[i],format='jd').iso[:10].replace('-',' '); ra=s[i,0,0]/15; h=int(ra); m=int((ra-h)*60); x=((ra-h)*60-m)*60; d=s[i,1,0]; q=abs(d); g=int(q); f=int((q-g)*60); y=((q-g)*60-f)*60
    return '     FAKE%03d  C'%(i%1000)+t+'.00000 '+'%02d %02d %05.2f '%(h,m,x)+('-' if d<0 else '+')+'%02d %02d %04.1f '%(g,f,y)+' '*8+'22.0 r      W84'
def lines():
    for i in (900,2600,3900): yield fake(i)
    yield from gzip.open('/home/user/work/kd/mpc/itf.txt.gz','rt',encoding='latin1')
for l in lines():
    N+=1
    try:
        de=int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600; de=-de if l[44]=='-' else de; k=l[15:25]
        if k not in dj: dj[k]=Time(k.replace(' ','-')).jd
        t=dj[k]+float('0'+l[25:32].strip())
        if not T[0]<t<T[-1]: continue
        i=int((t-T[0])//2)
        if abs(de-s[i,1,0])>.7: continue
        ra=int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600
    except ValueError: continue
    n+=1; f=(t-T[i])/2; c=u[i]*(1-f)+u[i+1]*f; c/=np.linalg.norm(c); d=np.degrees(np.arccos(np.clip(link.unit(ra*15,de)@c,-1,1)))*3600
    if d<10+(1.2 if NP else 3)*sp[i] and sp[i]<3600: H.append((round(float(d),1),round(float(sp[i]),1),l.strip()))
print('lines read',N,'within 0.7 deg in Dec',n,'latest date in file',max(dj),'near the path',len(H)); [print(h) for h in sorted(H)[:25]]

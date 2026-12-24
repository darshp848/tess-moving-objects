"""short.py FIT : poor orbits cannot be compared by elements. Every distant object (a over 12 au) is put back to the half-month of its designation
and to the end dates of its arc, where even a poor orbit is right, and compared with our object's place. MPC observations are fetched for those within 2.5 deg."""
import sys; from pk import *; import requests
z=np.load(W+sys.argv[1]); Cc=draw(z['p'],z['C'],60); G=sky(z['p'],[(t,geo(t)) for t in np.arange(2453000.5,2461390.5,5.)])[:,:,0]; TT=np.arange(2453000.5,2461390.5,5.); U_=link.unit(G[:,0],G[:,1])
def ours(jd): return np.array([np.interp(jd,TT,U_[:,i]) for i in range(3)]).T
H=[];n=0; dec=lambda c:'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'.index(c)
def ep(s): return Time('%d%s-%02d-%02d'%({'I':18,'J':19,'K':20}[s[0]],s[1:3],dec(s[3]),dec(s[4]))).jd
for l in gzip.open('/home/user/work/kd/mpc/MPCORB.DAT.gz','rt',encoding='latin1'):
    try: M,w,O,i,e,a=[float(l[x:y]) for x,y in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]
    except ValueError: continue
    if a<12 or e>=1: continue
    m=re.search(r'(19|20)(\d\d) ([A-HJ-Y])[A-Z]\d*',l[166:194]); 
    if not m or int(m.group(1)+m.group(2))<2004: continue
    k='ABCDEFGHJKLMNOPQRSTUVWXY'.index(m.group(3)); d0=Time('%s%s-%02d-%02d'%(m.group(1),m.group(2),k//2+1,8 if k%2==0 else 23)).jd; el=dict(a=a,e=e,i=i,node=O,peri=w,M=M,epoch=ep(l[20:25])-2400000.5); n+=1; ts=np.array([d0-7,d0,d0+7]); lt=a/link.C
    x=A.helio(el,ts-2400000.5-lt)+PG[np.round(ts-TG[0]).astype(int),0]-np.array([geo(t) for t in ts]); u=x/np.linalg.norm(x,axis=1)[:,None]; s=np.degrees(np.arccos(np.clip((u*ours(ts)/np.linalg.norm(ours(ts),axis=1)[:,None]).sum(1),-1,1))).min(); H.append((s,m.group(0),l[117:136].strip(),a,e,i,O,l[8:13]))
H.sort(); print('distant objects placed at their discovery:',n); 
for h in H[:200]:
    if h[0]>2.5: break
    try:
        o=requests.get('https://data.minorplanetcenter.net/api/get-obs',json=dict(desigs=[h[1]],output_format=['OBS80']),timeout=40).json()[0]['OBS80'].split('\n'); b=[]
        for q in o:
            if len(q)<56 or q[14] in 'sr': continue
            try: y,mo,d=q[15:32].split()[:3]; ra=int(q[32:34])+int(q[35:37])/60+float(q[38:44])/3600; de=int(q[45:47])+int(q[48:50])/60+float(q[51:56])/3600
            except ValueError: continue
            de=-de if q[44]=='-' else de; t=Time(f'{y}-{mo}-{int(float(d)):02d}').jd+float(d)%1
            if t>TT[0]: v=ours(t); b.append((np.degrees(np.arccos(np.clip(link.unit(ra*15,de)@v/np.linalg.norm(v),-1,1)))*3600,t))
        b.sort(); print('%.2f deg'%h[0],h[1],h[2],'H',h[7],'a %.1f e %.2f i %.1f node %.1f'%h[3:7],'nearest observation %.0f arcsec of %d'%(b[0][0],len(b)) if b else 'no usable obs',flush=True)
    except Exception as x: print('%.2f'%h[0],h[1],h[2],'obs failed',repr(x)[:60])
    time.sleep(.3)

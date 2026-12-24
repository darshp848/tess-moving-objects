import gzip,json,glob,os
K='/home/user/work/kd/'; med=dict(a=39.29,e=.306,i=15.634,node=99.65,peri=341.24)
n=0; H=[]
def chk(src,name,a,e,i,O,w,ex=''):
    dO=abs((O-med['node']+180)%360-180); dw=abs((O+w-med['node']-med['peri']+180)%360-180)
    if abs(i-med['i'])<1 and dO<4 and abs(a-med['a'])<6: H.append((abs(a-med['a'])/3+abs(i-med['i'])/.3+dO/1.5+dw/15,src,name,a,e,i,O,w,ex))
for f in ('MPCORB.DAT.gz','DAILY.DAT'):
    p=K+'mpc/'+f; op=gzip.open if f.endswith('gz') else open
    with op(p,'rt',encoding='latin1') as h:
        for l in h:
            try: w,O,i,e,a=[float(l[x:y]) for x,y in ((37,46),(48,57),(59,68),(70,79),(92,103))]
            except ValueError: continue
            n+=1; chk(f,l[:7]+' '+l[166:194].strip(),a,e,i,O,w,l[117:136])
print('orbits read',n)
for h in sorted(H)[:12]: print(h)

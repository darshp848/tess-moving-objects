"""Ranking table. Known detections per CCD-field: JPL orbits x measured completeness, scaled to the survey. New = known x measured new/known ratio x share not yet seen."""
import known as k, numpy as np
JD=[2458665.5,2459396.5,2460676.5]; VW=[k.view(j) for j in JD]
area=lambda lo,hi:4*np.pi*(np.sin(np.radians(hi))-np.sin(np.radians(lo)))*(180/np.pi)**2
def K(lo,hi,r0,r1,dV=0,ex=None):
    o=[]
    for v in VW:
        m=(abs(v['beta'])>=lo)&(abs(v['beta'])<hi)&(v['rate']>=r0)&(v['rate']<r1)&(v['r']>5.6)
        o.append(k.compl(v['V']-dV,v['rate'])[m].sum()/area(lo,hi)*144)
    return np.mean(o)
SF,SS=1.03,1.19              # measured / predicted, 118 fields
RF,RS=4.0/73,4.4/168         # new (confirmed 1, linked 0.6-0.7) over known found, 76 first-pass fields
print('ratios new/known fast %.3f slow %.3f; first pass new per field %.3f'%(RF,RS,(4+4.4)/76))
kf=lambda *a,**q:SF*K(*a,6,18,**q); ks=lambda *a,**q:SS*K(*a,1,6,**q)
rows=[]
def add(n,fields,h,f,s,share,lowhigh,false): 
    new=(f*RF+s*RS)*share; rows.append((n,fields,h,f+s,(f+s)/h,new,new/h,new*lowhigh[0]/h,new*lowhigh[1]/h,new*fields,false))
f12,f24,s12,s24=kf(6,18),kf(18,30),ks(6,18),ks(18,30); f1,s1=(f12+f24)/2,(s12+s24)/2
add('DONE first pass cam1 S1-23',76,.20,f1,s1,1,(.5,1.6),.64)
e=.8 # guess: loss from elongation and slow asteroids
add('Ecliptic S42-46 cam 1-2 (10 min)',33,.26,e*kf(0,12),e*ks(0,12),.65*.8,(.3,2),1.2)
add('Ecliptic S91-92 cam 1-2 (200 s)',13,.53,e*kf(0,12),e*ks(0,12),.65*.8,(.3,2),1.2)
add('Cam1 repeat S47-55 (10 min)',28,.26,f1,s1,.31,(.3,2),.6)
add('Cam1 repeat S56-90 (200 s)',90,.53,f1,s1,.31,(.3,2),.6)
fd,sd=(kf(6,18,dV=.37)+kf(18,30,dV=.37))/2,(ks(6,18,dV=.37)+ks(18,30,dV=.37))/2
rows.append(('S97-98 cam1, 55 days',8,1.0,fd+sd,fd+sd,(n:=((fd-.7*f1)*RF+(sd-.65*s1)*RS)),n,n*.4,n*2.5,n*8,.6))
add('Lat 30-42 (cam2 ccd3-4, S1-23)',40,.20,kf(30,42),ks(30,42),1,(.4,6),.6)
add('Lat 42-54 (cam2 ccd1-2, S1-23; cam1 S14-16,24-26)',52,.20,kf(42,54),ks(42,54),1,(.3,6),.6)
add('Lat 54-90 (cam3-4, S1-26)',208,.20,kf(54,90),ks(54,90),1,(.3,5),.6)
ex=SF*np.mean([K(6,30,18,26)]) 
def outer(r0,r1,bk):
    o=[]
    for v in VW:
        tr=(k.a<5.6)&(k.e<.3); m=(abs(v['beta'])>=6)&(abs(v['beta'])<30)&(v['rate']>=r0)&(v['rate']<r1)&(v['r']>4.5)&~tr&((k.i>90) if bk else (k.i<=90)); o.append(k.compl(v['V'],v['rate'])[m].sum()/area(6,30)*144)
    return np.mean(o)
add('18-26 px/day, not Trojans, cam1 rerun',76,.20,outer(18,26,False),0,1,(.3,3),.6)
add('Backward >18 px/day, r>4.5 au, cam1 rerun',76,.15,outer(18,40,True),0,1,(.2,5),.4)
add('Crowded |gal|<15 rerun, better star model',14,.20,.1*f1,.15*s1,1,(0,3),.6)
print(f"{'option':52s} fields  h/f  real/f real/h  new/f  new/h  (low-high)   total new  false/f")
for r in sorted(rows,key=lambda r:-r[6]): print(f"{r[0]:52s} {r[1]:4d} {r[2]:5.2f} {r[3]:6.2f} {r[4]:6.2f} {r[5]:7.4f} {r[6]:6.3f} ({r[7]:.3f}-{r[8]:.2f}) {r[9]:6.2f} {r[10]}")

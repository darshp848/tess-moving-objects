import re,sys,json; import numpy as np, math
src=open('/home/user/tess-moving-objects/tools/comet_check.py').read(); exec(src[:src.index('with ThreadPoolExecutor(2)')])
A=query(**{'sb-kind':'c'}); B=query(**{'sb-kind':'a','sb-cdata':json.dumps({'AND':['ad|GT|6']})})
D=[z for z in A+B if None not in z[1:7]]; nc=sum(None not in z[1:7] for z in A); print(len(A),'comets',nc,'usable',len(B),'asteroid-type reaching 6 au')
def tab(jd,ra0,de0):
    ra,de,r,d=place(D,jd); r2,d2,_,_=place(D,jd+1); vx=((r2-ra+180)%360-180)*np.cos(np.radians(de))*3600; vy=(d2-de)*3600
    s=np.degrees(np.arccos(np.clip(np.sin(np.radians(de))*math.sin(math.radians(de0))+np.cos(np.radians(de))*math.cos(math.radians(de0))*np.cos(np.radians(ra-ra0)),-1,1))); return s,vx,vy,r,d,ra,de
T=(2458610.3393,211.267,-30.087); s,vx,vy,r,d,ra,de=tab(*T)
row=lambda i:f'  {D[i][0].strip():34s} {s[i]:6.2f} deg r {r[i]:6.1f} d {d[i]:6.1f} vel {vx[i]:6.0f} {vy[i]:5.0f}  i {float(D[i][6]):.1f} e {float(D[i][1]):.3f} q {float(D[i][2]):.2f} node {float(D[i][5-0]) if 0 else float(D[i][4]):.1f} H {D[i][8]} M1 {D[i][9]} U {D[i][10]}'
print('peak: vel about -264, +75 "/day')
for t in ('2013 AZ60','2012 GM12'): [print(' test',row(i)) for i in range(len(D)) if t in D[i][0]]
print('nearest with r>4'); [print(row(i)) for i in np.argsort(np.where(r>4,s,999))[:12]]
inc=np.array([float(z[6]) for z in D]); node=np.array([float(z[4]) for z in D])
print('retrograde i>120, r 10-25, within 40 deg'); g=np.where((inc>120)&(r>10)&(r<25)&(s<40))[0]; [print(row(i)) for i in g[np.argsort(s[g])]]
print('i 135-154 and node 55-72, any place'); g=np.where((inc>135)&(inc<154)&(node>55)&(node<73))[0]; [print(row(i)) for i in g[np.argsort(s[g])][:40]]

# linkbox.py NAME1 X Y NAME2 x0 x1 y0 y1 v0 v1 : slow peaks z>=6.5 of field 2 in the box, and the orbit fit
import sys,json,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c']
import link;from from_peak import Small,convert
L='/home/user/work/lead/data/small/';R='/home/user/tess-moving-objects/results/part-c/'
n1,x,y,n2=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4];x0,x1,y0,y1,v0,v1=map(float,sys.argv[5:11])
F1=Small(L+n1,'slow');h1=min(json.load(open(R+n1+'_slow.json'))['peaks']['fwd'],key=lambda h:np.hypot(h['x']-x,h['y']-y));a=convert(F1,h1)
F2=Small(L+n2,'slow');P=json.load(open(R+n2+'_slow.json'));print('counts',P['count'])
from search import geom
for d in('fwd','rev'):
    for h in P['peaks'][d]:
        if not h.get('good') or h['z']<6.5: continue
        inb=x0<h['x']<x1 and y0<h['y']<y1;v=np.hypot(h['vx'],h['vy'])
        if d=='fwd':
            f=link.fit([a,convert(F2,h)]);vd=link.verdict(f)
        else: f=None;vd='-'
        print(d,f"x {h['x']:.1f} y {h['y']:.1f} v {h['vx']:.2f} {h['vy']:.2f} z {h['z']:.2f} box {inb} speed {v0<v<v1}",vd,{k:round(f[k],3) for k in('chi2','dof','prob','r','sigma_r','a','e','i','q')} if f and (inb or vd=='LINK') else '',h.get('known'))

import sys,json
o=json.load(open('/home/user/tess-moving-objects/results/archive/s17_orbit5.json'))['elements']; print({k:round(v[0],3) for k,v in o.items()})
for f in ('Distant.txt','Unusual.txt'):
    n=0; seen=[]
    for l in open(f):
        try: pe,no,inc,e,a=float(l[37:46]),float(l[48:57]),float(l[59:68]),float(l[70:79]),float(l[92:103])
        except ValueError: continue
        n+=1; d=l[166:194].strip()
        if a>12 and abs(inc-38.72)<3 and abs((no-218.55+180)%360-180)<8: seen.append((d,a,e,inc,no,pe,l[127:136].strip()))
        if any(x in d for x in ('2026 X','2026 W','2026 V','2026 Y')): seen.append(('recent',d,a,e,inc,no,pe,l[123:136].strip()))
    print(f,n); [print('  ',s) for s in seen]

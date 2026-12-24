import json,glob
C=[]
for f in sorted(glob.glob('fin/*.psv')):
    h=None; u=[]
    for l in open(f):
        if l[0] in '#!' or not l.strip(): continue
        q=[x.strip() for x in l.rstrip('\n').split('|')]
        if 'obsTime' in q: h=q; continue
        r=dict(zip(h,q)); u.append(dict(t=r['obsTime'],ra=float(r['ra']),de=float(r['dec']),s=[float(r['rmsRA']),float(r['rmsDec'])],stn=r['stn']))
    u.sort(key=lambda o:o['t']); C.append(dict(id='A'+str(int(f[4:6])),des='',arc='x',orb={},use=u)); print(C[-1]['id'],len(u),sorted({o['stn'] for o in u}),u[0]['t'][:10],u[-1]['t'][:10])
json.dump(C,open('nine.json','w'))

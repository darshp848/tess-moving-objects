import A19_orbit as o,json,numpy as np
K=json.load(open('kept.json')); mf=json.load(open('maskfit.json')); R={c:json.load(open(f'm_{c}.json')) for c in K}; row=lambda c:(R[c]['mjd'],R[c]['ra'],R[c]['dec'],*R[c]['rms'])
ex=[(mf[c]['mjd'],mf[c]['ra'],mf[c]['dec'],.045,.045) for c in mf]; X0=np.array(json.load(open('orbit.json'))['all']['state']); out={}
for t,rows in (('S13 pair instead of S1 pair',ex+[row(c) for c in K[2:]]),('all ten',ex+[row(c) for c in K]),('one exposure per night',[row(c) for c in K if c not in('729420-S1','817041-S25')])):
  F=o.Fit2(rows); X,c=F.solve(X0.copy()); F.solve(X); e=o.el(F); r,dx,dy=F.res(F.X); out[t]=dict(chi2=round(float(F.chi2),2),n=2*len(rows),a=[round(e['a'][0],2),round(e['sd']['a'],2)],e=round(e['e'][0],5),q=round(e['q'][0],4),i=round(e['i'][0],5)); print(t,out[t],np.round(-dx[0],3),np.round(-dy[0],3))
json.dump(out,open('sens.json','w'))

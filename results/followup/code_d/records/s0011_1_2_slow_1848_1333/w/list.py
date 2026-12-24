from common import *
C,S=cloud(1500,-420,420); m0=C.T0-2400000.5; Q=json.load(open(D+'sia_all.json')); X={}
for q in Q:
    if q.get('prodtype')!='image': continue
    o=q['obs_id']; t=Time(q['date_obs']).mjd; d=t-m0
    if abs(d)>235: continue
    k=(o,q['proctype']); w=re.search(r'siaRef=([^&]*?)\.fits.*?extn=(\d+)',q['access_url'].replace('&amp;','&'))
    if not w: continue
    if k not in X: a,b=known.unit2sky(C.at(t,'decam')); X[k]=dict(d=d,t=t,f=q['obs_bandpass'],exp=q['exptime'],ref=w[1],inst=q['instrument_name'],see=q['seeing'],zp=q['magzero'],prop=q['project_code'],obj=q['object'],ccd=[],a=a,b=b,n=np.zeros(len(a),bool))
    x=X[k]; x['ccd'].append(int(w[2])); s=.263 if 'DEC' in x['inst'].upper() else abs(float(q['im_scale'])); c=float(q['s_ra']),float(q['s_dec']); nx,ny=map(int,q['im_naxis'].split()); x['n']|=(abs((x['a']-c[0])*np.cos(np.radians(c[1])))*3600<max(nx,1)*s/2)&(abs(x['b']-c[1])*3600<ny*s/2)
for x in X.values(): x['share']=round(float(x.pop('n').mean()),3); x.pop('a'); x.pop('b')
for k,x in sorted(X.items(),key=lambda v:v[1]['d']):
    if x['share']>0: print(k,round(x['d'],3),x['f'],x['exp'],x['inst'],'share',x['share'],x['ref'],'see',x['see'],'zp',x['zp'],x['prop'],x['obj'][:20])
print('exposures in window',len(X),'holding part of the cloud',sum(x['share']>0 for x in X.values()),{q.get('prodtype') for q in Q}); json.dump({'|'.join(k):x for k,x in X.items()},open(D+'expo.json','w'))

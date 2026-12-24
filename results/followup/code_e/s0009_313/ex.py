from d0 import *
S=c.cloud(9,tr(313.4),n=4000,sig=10.,seed=1); m=S['t0']+56999.5; print({k:c.pc(S['el'][k]) for k in 'raeiq'},'chi2min',S['chi_min'],'neff',S['neff']); pickle.dump(S,open(D9+'cloud.pkl','wb'))
X=S['helio']; ok=np.where((S['el']['a']>0)&(S['el']['e']<.9))[0]; pl=c.places(S,[m+2400000.5+95])[0]; o=ok[np.argsort(pl[0][ok])]; R={}
for j in o[np.linspace(.05*len(o),.95*len(o)-1,4).astype(int)]:
    el=A.state_to_elements(X[j,:3],X[j,3:],S['jd'][j]-2400000.5-.0008); d=lambda q:Time(q,format='mjd').to_datetime().strftime('%Y %m %d')
    p=dict(lang='en',search='orbel',epoch=f"{el['epoch']+2400000.5:.5f}",a=f"{el['a']:.7f}",e=f"{el['e']:.7f}",i=f"{el['i']:.6f}",longi=f"{el['node']:.6f}",peri=f"{el['peri']:.6f}",anom=f"{el['M']:.6f}",epoch1=d(m-100),epoch2=d(m+100),eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    try:
        for r in csv.DictReader(io.StringIO(A.get(A.SSOIS,p,timeout=90).text),delimiter='\t'):
            if 'ZTF' in r['Telescope/Instrument']: continue
            R.setdefault((r['Telescope/Instrument'],r['Image'][:17] if r['Image'].startswith('c4d') else r['Image'].split()[0]),[float(r['MJD']),r['Filter'],r['Exptime'],0])[3]+=1
    except Exception as e: print('fail',str(e)[:100])
L=sorted((v[0],k,v) for k,v in R.items()); P=c.places(S,[T0(x[0]) for x in L]) if L else []
for (mj,k,v),(ra,de) in zip(L,P): cd=np.cos(np.radians(np.median(de))); w=np.sqrt(np.linalg.eigvalsh(np.cov(np.array([(ra-np.median(ra))*cd,de-np.median(de)])*3600))); print(k,'%.4f (%+.1f d)'%(mj,mj-m),v[1:],'RA %.4f Dec %.4f %.0f x %.0f arcsec'%(np.median(ra),np.median(de),w[1],w[0]))
json.dump([(k[1],mj,v[1],float(v[2])) for mj,k,v in L if 'DECam' in k[0]],open(D9+'ex.json','w'))

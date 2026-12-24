from c11 import *
sys.path.insert(0,'/root/work/fu13/b/tools/b'); import archives as A, csv, io
from astropy.time import Time
days=float(sys.argv[1]); out={}
def rows(el,a,b):
    d=lambda m: Time(m,format='mjd').to_datetime().strftime('%Y %m %d')
    p=dict(lang='en',search='orbel',epoch=f"{el['epoch']+2400000.5:.5f}",a=f"{el['a']:.7f}",e=f"{el['e']:.7f}",i=f"{el['i']:.6f}",longi=f"{el['node']:.6f}",peri=f"{el['peri']:.6f}",anom=f"{el['M']:.6f}",epoch1=d(a),epoch2=d(b+1),eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    s=A.get(A.SSOIS,p,timeout=90).text
    if not s.startswith('Image'): raise RuntimeError('SSOIS '+s[:200])
    return list(csv.DictReader(io.StringIO(s),delimiter='\t'))
for k,x in (('X',XT),('C',XC)):
    S=c.cloud(11,tr(x),n=2000,sig=6.); m=S['t0']+56999.5; X=S['helio']; ok=np.where((S['el']['a']>0)&(S['el']['e']<.9))[0]
    pl=c.places(S,[m+2400000.5+days])[0]; o=ok[np.argsort(pl[0][ok])]; R={}
    for j in o[np.linspace(.05*len(o),.95*len(o)-1,3).astype(int)]:
        el=A.state_to_elements(X[j,:3],X[j,3:],S['jd'][j]-2400000.5-.0008)
        try:
            for r in rows(el,m-days,m+days): R.setdefault((r['Telescope/Instrument'],r['Image'].split()[0]),dict(tel=r['Telescope/Instrument'],image=r['Image'].split()[0],mjd=float(r['MJD']),filt=r['Filter'],exptime=float(r['Exptime'] or 0),n=0))['n']+=1
        except Exception as e: print(k,'failed',str(e)[:150],flush=True)
    L=sorted(R.values(),key=lambda r:r['mjd']); out[k]=L; T={}
    for r in L: T[r['tel']]=T.get(r['tel'],0)+1
    print(k,T)
    for r in L:
        if 'ZTF' not in r['tel'] and 'WISE' not in r['tel']: print('  ',r['tel'],r['image'],'%.4f (%+.1f d)'%(r['mjd'],r['mjd']-m),r['filt'],r['exptime'],r['n'])
json.dump(out,open('/root/work/fu11/exp.json','w'))

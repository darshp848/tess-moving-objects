from orb import *; import requests,csv,io,time
f=np.load(sys.argv[1])[:300]; lo,hi=float(sys.argv[2]),float(sys.argv[3]); tab=[]
for d in np.arange(lo,hi,10.):
    e=[obs(J0-2400000.5+d+k,'geo') for k in (0,5,10)]; s=sky(f,e,4.); r0,r1,d0,d1=s[:,0].min()-1.2,s[:,0].max()+1.2,s[:,1].min()-1.1,s[:,1].max()+1.1; m=J0-2400000.5+d
    for k in range(4):
        try:
            t=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=f"SELECT instrument,exposure,ra,dec,mjd,filter,exptime,depth95 FROM nsc_dr2.exposure WHERE mjd BETWEEN {m} AND {m+10} AND ra BETWEEN {r0} AND {r1} AND dec BETWEEN {d0} AND {d1}"),timeout=60).text
            if t.startswith('instr'): break
        except requests.RequestException: pass
        time.sleep(2)
    else: print('fail',d); continue
    for r in csv.DictReader(io.StringIO(t)):
        q=sky(f,[obs(float(r['mjd']),'decam')],4.)[0]; u=known.sky2unit(*q); c=known.sky2unit(np.array([float(r['ra'])]),np.array([float(r['dec'])]))[:,0]; sep=np.degrees(np.arccos(np.clip(c@u,-1,1))); fr=(sep<1.05).mean()
        if fr>0: r.update(day=float(r['mjd'])+2400000.5-J0,frac=float(fr)); tab.append(r); print(round(r['day'],2),r['exposure'],r['filter'],r['exptime'],r['depth95'][:5],'share %.2f'%fr,'pred %.3f %.3f'%(np.median(q[0]),np.median(q[1])),flush=True)
json.dump(tab,open(sys.argv[4],'w'))

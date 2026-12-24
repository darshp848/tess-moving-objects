from fit import *
P2=[(58408.318943,121.900961,3.108127,.2),(58408.366497,121.901188,3.107640,.15),(58425.316036,121.943879,2.961017,.12),(58426.263945,121.942611,2.953661,.12),(58510.18319,120.66728-1.46/3600/.99879,2.81379-3.98/3600,.3),(58511.21041,120.644677,2.817535,.08)]
if __name__=='__main__':
    o,data=fit(P2,True,n=6); s=report(o[0],data,6); pickle.dump((o[0],s),open(D+'fit2.pkl','wb')); o1,data1=fit(P2,False,n=4); report(o1[0],data1,6)
    C=f.Cloud.__new__(f.Cloud); q=s[:1500]; Q=orbit.pack(fr,q,np.zeros(len(q))); C.O=orbit.Orbits(Q['bary'],Q['jd'],T7-3400,T7+2900,h=8.); C.T0=T7
    for d in (-3300,-2200,-1750,-1480,-1370,-1050,-430,-340,365,730,1100,1500,1900,2300,2800): ra,de,L,W=C.middle(m0+d); print(d,Time(m0+d,format='mjd').iso[:10],round(ra,4),round(de,4),'length, width "',round(L*60,1),round(W*60,1))
    # SSOIS list for the best orbit, all years
    sys.path.insert(0,'/home/user/fu/tools/b'); import archives as A,csv,io
    x=o[0][1]; Q=orbit.pack(fr,x[None],np.zeros(1)); el={k:float(v[0]) for k,v in Q['el'].items()}; X,V=Q['helio'][0][:3],Q['helio'][0][3:]; a,e=el['a'],el['e']; E=np.arctan2(X@V/np.sqrt(orbit.GM*a),1-np.linalg.norm(X)/a); M_=np.degrees(E-e*np.sin(E))%360; print('mean anomaly',M_,'epoch',Q['jd'][0]); L=[]
    for y0,y1 in (('2010 01 01','2014 12 31'),('2015 01 01','2018 09 30'),('2018 10 01','2020 12 31'),('2021 01 01','2023 12 31'),('2024 01 01','2026 12 20')):
        p=dict(lang='en',search='orbel',epoch=f"{Q['jd'][0]:.5f}",a=f'{a:.7f}',e=f'{e:.7f}',i=f"{el['i']:.6f}",longi=f"{el['node']:.6f}",peri=f"{el['peri']:.6f}",anom=f'{M_:.6f}',epoch1=y0,epoch2=y1,eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
        try: L+=list(csv.DictReader(io.StringIO(A.get(A.SSOIS,p,timeout=100).text),delimiter='\t'))
        except Exception as z: print(y0,str(z)[:100])
    json.dump(L,open(D+'ssois2.json','w')); seen=set()
    for r in sorted(L,key=lambda r:float(r['MJD'])):
        t=r['Telescope/Instrument']; k=(t,r['Image'][:17] if 'c4d' in r['Image'] or t.startswith('CTIO') else r['Image'][:12])
        if any(w in t.upper() for w in ('ZTF','WISE','TESS','SWIFT','GALEX','PALOMAR','CATALINA','NEAT')) or k in seen: continue
        seen.add(k); print(t,r['Image'].split()[0],round(float(r['MJD'])-m0,1),r['Filter'],r['Exptime'],r['Object_RA'],r['Object_Dec'])

from fit3 import *
t15=lambda s,e: Time(s).mjd+e/2/86400
P6=[(Time('2024-01-30T02:45:13').mjd+47/86400,127.861289-.0000155,0.176453+.0000035,.15)]
P5=P6+[(t15('2015-01-10T07:26:43',66),115.040008,4.904465,.15),(t15('2015-03-08T03:27:51',150),113.9773107,5.2030917,.12)]+P3
if __name__=='__main__':
    st=pickle.load(open(D+'fit5.pkl','rb'))[1]; o,data=fit(P5,True,n=4,starts=st); s=report(o[0],data,11); pickle.dump((o[0],s),open(D+'fit6.pkl','wb')); o1,d1=fit(P5,False,n=3,starts=s); report(o1[0],d1,11)
    x=o1[0][1]; Q=orbit.pack(fr,x[None],np.zeros(1)); el={k:float(v[0]) for k,v in Q['el'].items()}; X,V=Q['helio'][0][:3],Q['helio'][0][3:]; E=np.arctan2(X@V/np.sqrt(orbit.GM*el['a']),1-np.linalg.norm(X)/el['a']); M_=float(np.degrees(E-el['e']*np.sin(E))%360); dr=np.random.default_rng(1).multivariate_normal(x,o1[0][2],2000); e2=orbit.pack(fr,dr,np.zeros(2000))['el']; J=dict(note='ground positions only',epoch_jd_tdb=float(Q['jd'][0]),elements={**el,'M':M_},sigma={k:float(np.std(v)) for k,v in e2.items()},barycentric_icrf_state=Q['bary'][0].tolist(),chi2=float(o1[0][0]),numbers=22,positions=[dict(mjd_utc_middle=q[0],ra=q[1],dec=q[2],sigma_arcsec=q[3]) for q in P5]); json.dump(J,open('/home/user/tess-moving-objects/results/followup/s7_1_3_1666_1977_orbit.json','w'),indent=1); print('M',M_,'epoch',Q['jd'][0])
    # leave one night out
    N=[int(q[0]) for q in P5]
    for n in sorted(set(N)):
        k=[q for q,m in zip(P5,N) if m!=n]; oo,dd=fit(k,True,n=2,starts=s); dr=np.random.default_rng(1).multivariate_normal(oo[0][1],oo[0][2],500); out=[q for q,m in zip(P5,N) if m==n]; r,_=model(np.vstack([oo[0][1],dr]),[(*ground(q[0]),q[1],q[2],1.) for q in out]); print('left out',Time(n,format='mjd').iso[:10],'measured minus predicted "',[(round(-float(r[2*i,0]),2),round(-float(r[2*i+1,0]),2)) for i in range(len(out))],'error of the prediction',[(round(float(r[2*i,1:].std()),2),round(float(r[2*i+1,1:].std()),2)) for i in range(len(out))])
    C=f.Cloud.__new__(f.Cloud); q=s[:1500]; Q=orbit.pack(fr,q,np.zeros(len(q))); C.O=orbit.Orbits(Q['bary'],Q['jd'],T7-3400,T7+2950,h=8.); C.T0=T7
    for d in ('2010-02-28','2022-02-26','2026-03-15','2026-12-24'): t=Time(d).mjd; ra,de,L,W=C.middle(t,'decam'); print(d,round(ra,5),round(de,5),'length, width "',round(L*60,2),round(W*60,2))

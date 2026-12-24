"""Freeze predictions for the images not used in the fit: pred.py FITFILE OUT day0 day1"""
from check import *
import csv,re
if __name__=='__main__':
    o,s=pickle.load(open(D+sys.argv[1],'rb')); d0,d1=float(sys.argv[3]),float(sys.argv[4]); L=[r for r in json.load(open(D+'ssois2.json')) if r['Telescope/Instrument'].startswith('CTIO') and d0<float(r['MJD'])-m0<d1]; G={}
    for r in L:
        n=r['Image'].split()[0]; k=n[:17]; q=G.setdefault(k,dict(filt=r['Filter'][:2].strip(),exp=float(r['Exptime']),names=[],mjd=float(r['MJD'])))
        if re.search('_oo[iI]_',n): q['names'].append(n.replace('.fits.fz',''))
    C=cloud(s[:2000],d0-5,d1+5); out=[]
    for k,q in sorted(G.items()):
        t=Time(f'20{k[4:6]}-{k[6:8]}-{k[8:10]}T{k[11:13]}:{k[13:15]}:{k[15:17]}').mjd+q['exp']/2/86400 if k.startswith('c4d') else q['mjd']; U=C.at(t,'decam'); m=U.mean(1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; E,N=f.offsets(U,ra,de); cv=np.cov(E,N)+np.eye(2)*.1**2; L_=np.sqrt(np.linalg.eigvalsh(cv)[::-1]); p1=C.at(t+1/24,'decam').mean(1); mv=f.offsets((p1/np.linalg.norm(p1))[:,None],ra,de)
        out.append(dict(ref=k,filt=q['filt'],exp=q['exp'],mjd=t,day=t-m0,ra=ra,de=de,cov=cv.tolist(),names=q['names'],motion=[float(mv[0][0]),float(mv[1][0])])); print(k,q['filt'],q['exp'],'day %.1f'%(t-m0),'%.6f %.6f'%(ra,de),'1 sigma %.2f x %.2f"'%tuple(L_),'motion "/h %.2f %.2f'%tuple(out[-1]['motion']),q['names'])
    json.dump(out,open(D+sys.argv[2],'w'),indent=0)

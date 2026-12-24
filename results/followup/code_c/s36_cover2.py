"""s36_cover2.py CHAIN MJD0 MJD1 STEP OUT: DECam chips (ls_dr11, nsc_dr2, raw list), CADC planes that hold the predicted place. Lists only."""
import s36_orb as orb,sys,re,json,csv,io,requests,time,numpy as np,pandas as pd; from matplotlib.path import Path; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,orb.W); from q2 import q
ch=np.load(orb.W+sys.argv[1]); C=ch[::max(1,len(ch)//300)]; a0,a1,st=map(float,sys.argv[2:5]); out=[]
def prev(m,s): return orb.sky(C,[orb.obs(m,s)])[0]
def add(src,k,band,ex,m,prop,polys,site,**kw):
    s=prev(m,site); f=0
    for n,p in polys:
        g=Path(p).contains_points(s.T).mean()
        if g: f+=g; kw.setdefault('chips',[]).append((n,round(float(g),2)))
    if f: md=np.median(s,1); out.append(dict(src=src,image=k,band=band,exptime=float(ex),mjd=float(m),prop=prop,share=float(f),ra=float(md[0]),dec=float(md[1]),sdE=float(s[0].std()*3600*np.cos(np.radians(md[1]))),sdN=float(s[1].std()*3600),**kw))
def win(a):
    s=np.concatenate([orb.sky(C[::10],[orb.obs(a+x,'geo')])[0] for x in np.linspace(0,st,5)],1); r=((s[0]-s[0,0]+180)%360-180)+s[0,0]; c=np.cos(np.radians(s[1].mean())); w=f"BETWEEN {r.min()-1.3/c} AND {r.max()+1.3/c}"; d=f"BETWEEN {s[1].min()-1.3} AND {s[1].max()+1.3}"; m=f"BETWEEN {a} AND {a+st}"
    A=q(f"select image_filename,ccdname,expnum,filter,exptime,mjd_obs,fwhm,psfdepth,ccd_cuts,propid,ra0,dec0,ra1,dec1,ra2,dec2,ra3,dec3 from ls_dr11.ccds_annotated where camera='decam' and mjd_obs {m} and ra {w} and dec {d}")
    B=q(f"select exposure,expnum,mjd,ra,dec,filter,exptime,depth95,fwhm from nsc_dr2.exposure where mjd {m} and ra {w} and dec {d}")
    R=q(f"select fileref,exptime,mjd_obs,propid,s_ra,s_dec,filt_str from ivoa_raw.raw_all where mjd_obs {m} and s_ra {w} and s_dec {d} and instrument_name='DECam'")
    Q=f"SELECT o.collection,o.instrument_name,o.observationID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.dataRelease,p.position_bounds FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{s[0].mean()%360 if np.ptp(s[0])<90 else s[0,0]:.4f},{s[1].mean():.4f},{max(np.ptp(r)*c,np.ptp(s[1]))/2+.2:.2f}),p.position_bounds)=1 AND p.time_bounds_lower {m} AND o.collection NOT IN ('TESS','MAST','HST','JCMT','NEOSSAT','FUSE','BLAST','IRIS','WISE','VLASS')"; K=None
    for _ in range(3):
        try: t=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',params=dict(LANG='ADQL',FORMAT='csv',QUERY=Q),timeout=(20,90)); K=list(csv.DictReader(io.StringIO(t.text))) if t.ok else None
        except requests.RequestException: pass
        if K is not None: break
        time.sleep(3)
    return a,A,B,R,K
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex:
        for a,A,B,R,K in ex.map(win,np.arange(a0,a1,st)):
            n=len(out); have=set()
            if len(A):
                for e,g in A.groupby('expnum'): x=g.iloc[0]; have.add(e); add('ls11',x.image_filename.split('/')[-1][:17],x['filter'],x.exptime,x.mjd_obs+x.exptime/172800,x.propid,[(r.ccdname,[(r[f'ra{i}'],r[f'dec{i}']) for i in range(4)]) for _,r in g.iterrows()],'decam',expnum=int(e),file=x.image_filename,depth=float(g.psfdepth.median()),fwhm=float(g.fwhm.median()))
            if len(B):
                for _,x in B.iterrows():
                    if x.expnum not in have: th=np.linspace(0,6.283,40); have.add(x.expnum); add('nsc',x.exposure,x['filter'],x.exptime,x.mjd+x.exptime/172800,'',[('field',np.c_[x.ra+1.05*np.cos(th)/np.cos(np.radians(x.dec)),x.dec+1.05*np.sin(th)])],'decam',expnum=int(x.expnum),depth=float(x.depth95))
            if len(R):
                k11={o['image'][:15] for o in out}
                R['k']=R.fileref.str[:15]
                for k,g in R.groupby('k'):
                    if k in k11: continue
                    x=g.iloc[0]; f=prev(x.mjd_obs+x.exptime/172800,'decam'); md=np.median(f,1); dd=np.hypot((g.s_ra-md[0])*np.cos(np.radians(md[1])),g.s_dec-md[1]); 
                    if dd.min()<.2: out.append(dict(src='raw',image=x.fileref[:17],band=str(x.filt_str)[:1],exptime=float(x.exptime),mjd=float(x.mjd_obs+x.exptime/172800),prop=x.propid,share=float('nan'),ra=float(md[0]),dec=float(md[1]),sdE=float(f[0].std()*3600),sdN=float(f[1].std()*3600),near=float(dd.min())))
            seen=set()
            for x in K or []:
                if x['observationID'] in seen or not x['time_exposure']: continue
                P=[]
                for part in re.split(r'[A-Za-z]+',x['position_bounds'] or ''):
                    v=[float(z) for z in re.findall(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?',part)]
                    if len(v)>=6: P.append(('outline',np.array(v[:len(v)//2*2]).reshape(-1,2)))
                seen.add(x['observationID']); add('cadc-'+x['collection']+' '+x['instrument_name'],x['observationID'],x['energy_bandpassName'],x['time_exposure'],float(x['time_bounds_lower'])+float(x['time_exposure'])/172800,'',P,'cfht',release=x['dataRelease'][:10])
            print('%.0f'%a,orb.Time(a,format='mjd').iso[:10],'ls11',A.expnum.nunique() if len(A) else 0,'nsc',len(B),'raw',len(R),'cadc',None if K is None else len(K),'hits',len(out)-n,flush=True)
    out.sort(key=lambda o:o['mjd']); json.dump(out,open(orb.W+sys.argv[5],'w'))
    for o in out: print(o['src'],o['image'][:26],o['band'][:6],'%.0f'%o['exptime'],orb.Time(o['mjd'],format='mjd').iso[:16],o['prop'],'share %.2f'%o['share'],o.get('chips',''),'%.4f %.4f sd %.1f %.1f'%(o['ra'],o['dec'],o['sdE'],o['sdN']),'depth %s'%o.get('depth'),o.get('release',''),o.get('near',''))

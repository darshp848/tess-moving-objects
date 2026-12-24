"""Known asteroids on other chips of the same exposures, measured with the same code against JPL Horizons (from W84, at the middle time)."""
import requests,time; from run1 import *; from known_orbit import places; from concurrent.futures import ProcessPoolExecutor as PP
sys.path[:0]=['/home/user/tess-moving-objects/mpc/code']; import fetch as f; from astropy.coordinates import SkyCoord
K=json.load(open(S+'a11/code1_locked.json'))['positions']
def sky_b(n,i):
    F=Frame(i); c=SkyCoord(F.h0['TELRA'],F.h0['TELDEC'],unit=('hourangle','deg'))
    for k in range(3):
        try:
            r=requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',params={'-ep':'%.8f'%(2400000.5+K[n]['mjd_mid']),'-ra':'%.5f'%c.ra.deg,'-dec':'%.5f'%c.dec.deg,'-rd':'0.95','-mime':'json','-output':'basic','-observer':'W84','-filter':'2','-refsys':'EQJ2000','-from':'python-astro-client'},timeout=60,headers={'User-Agent':'python-astro-client/1.0'}); j=r.json()
            if isinstance(j,list): return j
            print(n,str(j)[:200],flush=True)
        except Exception as e: print(n,repr(e)[:100],flush=True)
        time.sleep(4)
    return []
def meas(a):
    n,name,l,ra,de,vE,vN,V=a; i=l['id'].replace('decam-','')
    try:
        F=Frame(i); P,o,sn,r,r0,nb=build(F); R=stars(F,P,(o,sn,r,r0),f.gaia(ra,de)); x,y=map(float,F.w.all_world2pix(ra,de,0)); t=tie(R,x,y,1.); q=F.w.all_world2pix(ra-t['d'][0]/3600/np.cos(np.radians(de)),de-t['d'][1]/3600,0); T=psffit(F,P,*map(float,q)); t=tie(R,T[0],T[1],1.); a1,d1=sky(F,T[0],T[1],t['d']); X,Y=int(T[0]+.5),int(T[1]+.5); fl=int((F.dq[max(0,Y-5):Y+6,max(0,X-5):X+6]!=0).sum())
        dE,dN=(a1-ra)*np.cos(np.radians(de))*3600,(d1-de)*3600; v=np.hypot(vE,vN)/3600; along=(dE*vE+dN*vN)/3600/v; cross=(dE*vN-dN*vE)/3600/v; s=np.sqrt((T[4]**2+T[5]**2)/2*.263**2+t['tie'][0]**2+.02**2)
        return dict(exposure=n,filter=F.h0['FILTER'][0],asteroid=name,V=V,chip=i,dE=dE,dN=dN,speed_arcsec_s=v,along=along,cross=cross,dt_s=along/v,edt_s=s/v,sn=T[2]/T[3],chi2=T[6],flag=fl,n_gaia=t['n'],sig=s)
    except Exception as e: return dict(exposure=n,asteroid=name,err=repr(e)[:200])
if __name__=='__main__':
    J=[]; cache=S+'a11/ast2_jobs.json'
    if os.path.exists(cache) if (os:=__import__('os')) else 0: J=json.load(open(cache))
    else:
        for n in('c4d_140813_095040','c4d_181002_055503','c4d_181103_042924','c4d_181104_043623'):
            j=sky_b(n,dict(LIST)[n]); c=sorted([q for q in j if 17.5<float(q['VMag (mag)'])<21.2 and float(q['Err (arcsec)'] if 'Err (arcsec)' in q else list(q.values())[6])<.7],key=lambda q:float(q['VMag (mag)'])); print(n,len(j),len(c),flush=True); k=0
            for q in c:
                if k>=4: break
                num=q.get('Num'); 
                try: h=places((str(num)+';') if num else 'DES='+q['Name']+';',[K[n]['mjd_mid']],'1,3')[0]
                except Exception as e: print('H',q['Name'],repr(e)[:80]); continue
                ra,de,vE,vN=map(float,h[3:7]); L=[e for e in f.list_exposures(ra,de,('ls-dr11','ls-dr10')) if e['name']==n]
                if not L: print('   off chip',q['Name']); continue
                f.ccd(L[0]['lay'],L[0]['id']); f.gaia(ra,de); J.append((n,'%s %s'%(num,q['Name']),L[0],ra,de,vE,vN,float(q['VMag (mag)']))); k+=1; print('  ',J[-1][1],L[0]['id'],L[0]['filt'],flush=True)
                json.dump(J,open(cache,'w'))
    with PP(2) as x: O=list(x.map(meas,J))
    json.dump(O,open(S+'a11/ast2.json','w'),indent=1,default=float); [print({k:(round(float(v),3) if isinstance(v,(float,np.floating)) else v) for k,v in o.items()}) for o in O]

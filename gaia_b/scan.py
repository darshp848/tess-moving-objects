"""Days (4-revolution folders) in which Gaia's fields crossed an ecliptic box."""
import sys, numpy as np, pyarrow.parquet as pq, glob
EPS=np.radians(23.4392911)
REV=21600_000_000_000  # ns per 6 h revolution
def ecl(ra,dec):
    ra,dec=np.radians(ra),np.radians(dec)
    x,y,z=np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)
    ye,ze=y*np.cos(EPS)+z*np.sin(EPS),-y*np.sin(EPS)+z*np.cos(EPS)
    return np.degrees(np.arctan2(ye,x))%360,np.degrees(np.arcsin(ze))
def crossings(sldir,box,pad=0.6):
    l0,l1,b0,b1=box; out=[]
    for f in sorted(glob.glob(sldir+'/rev*.parquet')):
        t=pq.read_table(f,columns=['obmt_time','ra_fov1','dec_fov1','ra_fov2','dec_fov2'])
        ob=t['obmt_time'].to_numpy()
        for k in (1,2):
            l,b=ecl(t[f'ra_fov{k}'].to_numpy().astype(float),t[f'dec_fov{k}'].to_numpy().astype(float))
            m=((l-l0+pad)%360<l1-l0+2*pad)&(b>b0-pad)&(b<b1+pad)
            out.append(ob[m])
    return np.sort(np.concatenate(out))
if __name__=='__main__':
    box=list(map(float,sys.argv[2:6])); o=crossings(sys.argv[1],box)
    np.save(sys.argv[6],o)
    r=o//REV; print(box,'days',len(np.unique(r//4)),'revs',len(np.unique(r)),'exposure s',len(o)*10)

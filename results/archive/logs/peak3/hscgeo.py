"""HSC: which CCD holds the predicted place. Frame headers (rough TAN WCS: focal-plane pixel geometry) from SMOKA info pages + lab distortion of lsst/obs_subaru."""
import re,sys,json,time,requests,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph
from concurrent.futures import ThreadPoolExecutor
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'
src=open('g_camera.py.txt').read()
def lst(n): return np.array([float(x) for x in re.search(n+r' = \[(.*?)\]',src,re.S)[1].split(',')])
XC,YC=lst('xCoeffsList'),lst('yCoeffsList')
def poly(c,x,y,o=9):
    s=0;k=0
    for i in range(o+1):
        for j in range(o+1-i): s=s+c[k]*x**i*y**j; k+=1
    return s
def fp2ang(x,y): return poly(XC,x,y),poly(YC,x,y)      # focal-plane pixels -> "pixels" of 0.168" on the sky (tangent plane)
def ang2fp(u,v):
    x,y=u,v
    for _ in range(30):
        a,b=fp2ang(x,y); x,y=x+(u-a),y+(v-b)
    return x,y
def hdr(fid,date):
    for k in range(4):
        try:
            t=S.get(f'https://smoka.nao.ac.jp/info.jsp?frameid={fid}&date_obs={date}&i=0',timeout=(15,60)).text; t=re.sub(r'<[^>]*>','',t); h={}
            for l in t.split('\n'):
                m=re.match(r"\s*([A-Z0-9_\-]+)\s*=\s*('?)(.*?)\2\s*(/.*)?$",l.strip())
                if m and m[1] not in h: h[m[1]]=m[3].strip()
            if 'CRPIX1' in h: return h
        except Exception as e: print(fid,type(e).__name__)
        time.sleep(3)
if __name__=='__main__':
    # check of the distortion at a few radii
    for r in (0,5000,10000,13000,15500,16500): print(r,[round(float(q),1) for q in fp2ang(float(r),0.)],round(float(fp2ang(0.,float(r))[1]),1))
    J={}
    def one(a): return a,hdr(*a)
    jobs=[(f'HSCA136502{i:02d}'[:10]+f'{i:02d}' if 0 else f'HSCA136502{i:02d}','2018-01-11') for i in range(100)]
    jobs+=[(f'HSCA1365{3}{i-100:03d}'[:9]+'x' if 0 else f'HSCA136503{i-100:02d}','2018-01-11') for i in range(100,112)]
    with ThreadPoolExecutor(3) as ex:
        for a,h in ex.map(one,jobs): J[a[0]]=h
    json.dump(J,open('hsc_hdr_136502.json','w')); print(len(J),sum(v is not None for v in J.values()))

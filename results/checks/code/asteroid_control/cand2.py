"""Step 1b: 1003721 and 1285454 are missing or incomplete in the viewer's exposure list, so the chip comes from the chip centres."""
import sys,json,numpy as np; from cand import *; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code/peak3_final')
R=[r for r in json.load(open(W+'/dat/ccds.json')) if r[2]]; C=json.load(open(W+'/dat/cand.json')) if __name__=='__main__' else []
def off(ra,de,r0,d0): return (ra-r0)*np.cos(np.radians(d0))*3600/.2626,(de-d0)*3600/.2626
if __name__=='__main__':
    # check of the method: the known chips of the other images, layout moved by the pointing
    L={}
    for e,c,ra,de,br,bd in R:
        if e==1285454: L[c]=off(ra,de,br,bd)
    def find(ra,de,e):
        b=[r for r in R if r[0]==e]; own={r[1]:(r[2],r[3]) for r in b}; br,bd=b[0][4:]; best=[]
        for c in L:
            if c in own: dx,dy=off(ra,de,*own[c])
            else: x,y=off(ra,de,br,bd); dx,dy=x-L[c][0],y-L[c][1]
            if abs(dx)<2035 and abs(dy)<1010: best.append((c,dx,dy))
        return best
    ok=[(find(c['ra'],c['dec'],c['expnum']) or [('none',)])[0][0]==c['chip'] for c in C if c['expnum'] not in (1003721,1285454)]; print('layout check: same chip in',sum(ok),'of',len(ok))
    J=[]
    for o in OBS:
        if o['expnum'] in (1003721,1285454):
            for x in sky(o):
                f=find(x['ra'],x['dec'],o['expnum'])
                if f: x.update(chip=f[0][0],x=None,y=None,dxE=f[0][1],dyN=f[0][2]); J.append((o,x))
    def one(a):
        o,x=a; x['jpl']=hor(o,x); x['geo']=hor(o,x,'500@399'); return x
    with ThreadPoolExecutor(4) as ex: list(ex.map(one,J))
    C=[c for c in C if c['expnum'] not in (1003721,1285454)]+[dict(image=o['image'][4:],expnum=o['expnum'],own_chip=o['ccd'],filter=o['filter'],exptime=o['exptime_s'],mjd=o['mjd_mid_utc'],**x) for o,x in J]
    json.dump(C,open(W+'/dat/cand.json','w'),indent=1)
    for o,x in J:
        q=x['jpl']
        if q: print(o['image'][4:],o['ccd'],'|',x['num'],x['name'],x['chip'],'V',q['V'],'3sig',q['s3'],q['arc'])

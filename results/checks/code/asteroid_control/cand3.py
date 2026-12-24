"""Step 1c, no pixels: fainter list (V 21.5 to 22.5, SkyBoT error under 1.5 arcsec) for the five asked images, which are deep enough; adds to cand.json.
Run cand3.py after cand2.py. Prints every asteroid of 1003721 near a chip."""
import json,sys,numpy as np; import cand,cand2; from cand import *
R=cand2.R; off=cand2.off; L={}
for e,c,ra,de,br,bd in R:
    if e==1285454: L[c]=off(ra,de,br,bd)
def find(ra,de,e,m=0):
    b=[r for r in R if r[0]==e]; own={r[1]:(r[2],r[3]) for r in b}; br,bd=b[0][4:]; best=[]
    for c in L:
        if c in own: dx,dy=off(ra,de,*own[c])
        else: x,y=off(ra,de,br,bd); dx,dy=x-L[c][0],y-L[c][1]
        if abs(dx)<2035+m and abs(dy)<1010+m: best.append((c,round(float(dx)),round(float(dy))))
    return best
if __name__=='__main__':
    C=json.load(open(W+'/dat/cand.json')); have={(c['image'],c['name']) for c in C}; J=[]
    def sk2(o):
        t=get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',{'-ep':'%.8f'%(o['mjd_mid_utc']+2400000.5),'-ra':o['ra_deg'],'-dec':o['dec_deg'],'-rd':2.1,'-mime':'text','-output':'object','-loc':'W84','-filter':0,'-objFilter':100,'-from':'astro-client'},t=100); A=[]
        for l in t.splitlines():
            q=[x.strip() for x in l.split('|')]
            if l.startswith('#') or len(q)<8: continue
            h=[float(x) for x in q[2].split()]; d=[abs(float(x)) for x in q[3].split()]; A.append(dict(num=q[0],name=q[1],ra=15*(h[0]+h[1]/60+h[2]/3600),dec=d[0]+d[1]/60+d[2]/3600,cls=q[4],V=float(q[5]),err=float(q[6]),dist=float(q[7])))
        return A
    O=[o for o in OBS if o['expnum'] in (721226,966793,1003721,1003722,1285454)]
    with ThreadPoolExecutor(3) as ex: S=list(ex.map(sk2,O))
    for o,s in zip(O,S):
        if o['expnum']==1003721: print('1003721, V<21.5:',[(x['name'],x['V'],find(x['ra'],x['dec'],1003721,60)) for x in s if x['V']<=21.5 and x['err']<1.5],'pointing',[r[4:] for r in R if r[0]==1003721][0],'object',o['ra_deg'],o['dec_deg'])
        for x in s:
            if (o['image'][4:],x['name']) in have or not 17<=x['V']<=22.5 or x['err']>=1.5: continue
            f=find(x['ra'],x['dec'],o['expnum'])
            if f: x.update(chip=f[0][0],x=None,y=None,dxE=f[0][1],dyN=f[0][2]); J.append((o,x))
    def one(a):
        o,x=a; x['jpl']=hor(o,x); x['geo']=hor(o,x,'500@399'); return x
    with ThreadPoolExecutor(4) as ex: list(ex.map(one,J))
    for o,x in J:
        q=x['jpl']
        if q: print(o['image'][4:],o['ccd'],'|',x['num'],x['name'],x['chip'],'V',q['V'],'3sig',q['s3'],q['arc'])
    C+=[dict(image=o['image'][4:],expnum=o['expnum'],own_chip=o['ccd'],filter=o['filter'],exptime=o['exptime_s'],mjd=o['mjd_mid_utc'],**x) for o,x in J]
    json.dump(C,open(W+'/dat/cand.json','w'),indent=1); print(len(C))

from orb import *; import csv,io,time,requests
x=np.load('j44_x.npy'); out={}
for d in range(1085,1200,10):
    m=J0-2400000.5+d; s=sky(x[None],[obs(m,'geo')],4.)[0]; ra,de=s[:,0]
    for i in range(14):
        try:
            r=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS=f'{ra:.5f},{de:.5f}',ct='csv',COLUMNS='obsjd,infobits,filefracday,field,filtercode,ccdid,qid,exptime,maglimit,seeing,ra1,dec1,ra2,dec2,ra3,dec3,ra4,dec4',WHERE=f'obsjd>{m+2400000.5-5.01} AND obsjd<{m+2400000.5+5.01}'),timeout=(10,60))
            if r.ok and 'obsjd' in r.text: break
        except requests.RequestException as e: pass
        time.sleep(2)
    else: print('failed',d,flush=True); continue
    n=0
    for q in csv.DictReader(io.StringIO(r.text)):
        j=float(q['obsjd']); im=f"ztf_{q['filefracday']}_{int(q['field']):06d}_{q['filtercode']}_c{int(q['ccdid']):02d}_o_q{q['qid']}_sciimg.fits"; n+=1
        out[im]=dict(image=im,mjd=j-2400000.5,filt=q['filtercode'],exptime=float(q['exptime']),maglim=float(q['maglimit']),seeing=float(q['seeing']),bits=int(q['infobits']),poly=[[float(q[f'ra{i}']),float(q[f'dec{i}'])] for i in (1,2,3,4)])
    print(d,round(ra,3),round(de,3),n,flush=True)
L=sorted(out.values(),key=lambda r:r['mjd']); json.dump(L,open('ztf21.json','w'))
for r in L: print(round(r['mjd']-J0+2400000.5,2),r['image'],r['filt'],r['maglim'],r['seeing'],r['bits'])

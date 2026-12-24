from pr3 import *; import pix,re,requests,archives as Ar
f=load('g2'); LST=[]; src='/root/.claude/projects/-home-user-tess-moving-objects/8d2459d6-5944-56d9-bcab-728e9582598b/tool-results/br56qiudn.txt'; seen=set()
for ln in open(src):
    p=ln.split()
    if len(p)>5 and p[0]=='CTIO-4m/DECam' and p[1][:4]=='c4d_':
        k=p[1][:17]; 
        try: ex=float(p[4]); mj=float(p[2])
        except ValueError: continue
        if k not in seen and ex>=20 and (mj<57800 or 58300<mj<58320 or 58261<mj<58262 or mj>59270): seen.add(k); LST.append((k,mj,p[3],ex))
P,_=where(f,[x[1] for x in LST],[l.site]*len(LST),200); C={}; out=[]
for x,(ra,de) in zip(LST,P):
    V,w=ell(ra,de); key=(round(ra[0],2),round(de[0],2))
    if key not in C:
        try: L=pix.lst(ra[0],de[0])
        except Exception as e: L={}
        try: s=requests.get('https://datalab.noirlab.edu/sia/calibrated_all',params=dict(POS=f'{ra[0]:.5f},{de[0]:.5f}',SIZE='0.01'),timeout=60).text; R=sorted(set(re.findall(r'c4d_\d{6}_\d{6}_o[op]i\w*',s)))
        except Exception: R=[]
        C[key]=(L,R)
    L,R=C[key]; a=Ar.decam_sec(x[0]); m=[v for i,v in L.items() if Ar.decam_sec(i)[0]==a[0] and abs(Ar.decam_sec(i)[1]-a[1])<4]; q=[i for i in R if Ar.decam_sec(i)[0]==a[0] and abs(Ar.decam_sec(i)[1]-a[1])<4]
    print(x[0],'%.5f'%x[1],x[2],'%.0f s'%x[3],'RA %.5f Dec %.5f  1 sigma %.1f x %.1f'%(ra[0],de[0],w[1],w[0]),'viewer' if m else '','SIA' if q else '',flush=True); out.append((*x,m[0] if m else None,bool(q)))
json.dump(out,open(D11+'pr9.json','w'))

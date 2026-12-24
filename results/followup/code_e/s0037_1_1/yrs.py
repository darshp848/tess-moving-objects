from gc_ import *; f=pickle.load(open(D9+'a2.pkl','rb')); f['g']=c.M(37,tr(X0)); G=np.arange(57750,60500,4.); Pq=pred(f,G); sun=lambda g:known.sun_state(g+2400000.5)[0][0]-known.eph()[0,3].compute(g+2400000.5)/known.AU
def one(a):
    g,(ra,de,V,w)=a; s=sun(g); r=[]
    if known.sky2unit(ra,de).ravel()@(s/np.linalg.norm(s))>.45: return r
    for o in ((0,0),(.12,0),(-.12,0)):
        try: L=pix.lst(ra+o[0],de)
        except Exception: r.append(('ERR',)); continue
        for i,v in L.items():
            m=re.match(r'c4d_(\d\d)(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)',i); t=Time(f'20{m[1]}-{m[2]}-{m[3]}T{m[4]}:{m[5]}:{m[6]}').mjd
            if abs(t-g)<=2.1: r.append((i,v[2],round(t+.0006,4)))
    return r
with ThreadPoolExecutor(4) as ex: R=sum(ex.map(one,zip(G,Pq)),[])
E_=sorted({x for x in R if x[0]!='ERR'},key=lambda x:x[2]); print('errors',sum(x[0]=='ERR' for x in R),'exposures',len(E_)); O=[]
for x,p in zip(E_,pred(f,[x[2] for x in E_])):
    try: L=pix.lst(p[0],p[1]); v=L.get(x[0])
    except Exception: v=None
    print(*x,'RA %.5f Dec %.5f 1 sigma %.1f x %.1f'%(p[0],p[1],p[3][1],p[3][0]),'pixels' if v else 'no CCD at the place',flush=True); O.append((*x,bool(v)))
json.dump(O,open(D9+'yrs.json','w'))

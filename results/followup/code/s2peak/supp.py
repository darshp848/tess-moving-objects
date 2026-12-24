import sys,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/tools/b'); import archives as A
S=json.load(open('../sd/supp.json')); m=58367.3185; ob=A.earth(m)[0].reshape(-1,3); L=np.array([np.cos(np.radians(-17.7497))*np.cos(np.radians(353.2573)),np.cos(np.radians(-17.7497))*np.sin(np.radians(353.2573)),np.sin(np.radians(-17.7497))]); X=ob[0]+6.27*L; ce,se=np.cos(A.EPS),np.sin(A.EPS)
o=[];n=np.zeros(4,int)
for q in S:
    a,e=q.get('a'),q.get('e')
    if a is None or e is None: n[3]+=1; continue
    if not(a*(1-e)<8.2 and (a<0 or a*(1+e)>6.4)): n[0]+=1; continue
    if q.get('M') is None or q.get('epoch') is None or q.get('node') is None or e>=1 or a<0:
        n[1]+=1
        if q.get('node') is not None and q.get('i') is not None:
            i,N=np.radians([q['i'],q['node']]); p=np.array([np.sin(i)*np.sin(N),-np.sin(i)*np.cos(N),np.cos(i)]); h=np.array([np.sin(np.radians(12.36))*np.sin(np.radians(57.8)),-np.sin(np.radians(12.36))*np.cos(np.radians(57.8)),np.cos(np.radians(12.36))]); print('no place, plane differs %.1f deg'%np.degrees(np.arccos(p@h)),q['name'],a,e,q['i'],q['src'][:30])
        else: print('no node',q['name'],a,e,q.get('i'),q['src'][:30])
        continue
    n[2]+=1; el=dict(a=a,e=e,i=q['i'],node=q['node'],peri=q['peri'],M=q['M'],epoch=q['epoch']-2400000.5); r=A.helio(el,m)[0]; D=r-ob[0]; d=np.linalg.norm(D); o.append((np.degrees(np.arccos(np.clip(D@L/d,-1,1))),q['name'],round(a,2),round(e,2),q['i'],round(d,2),q['src'][:20]))
print('of',len(S),'outside r range',n[0],'no place',n[1],'computed',n[2],'no a/e',n[3]); o.sort(); print(*o[:8],sep='\n')

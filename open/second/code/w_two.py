"""W: every combination in which two of the five nights hold another source than the best one. usage: w_two.py de440s.bsp DIR x"""
import sys; exec(open("w_link.py").read().split('if __name__')[0])
import time; t0=time.time(); S=[T,E1,E2,E3,E4]; G0=[bright(E)[0] for E in S]; F,b=test(G0); p=b[0]; R=[]
for i,j in itertools.combinations(range(5),2):
    for a in S[i]:
        for c in S[j]:
            if a is G0[i] or c is G0[j]: continue
            M=list(G0); M[i]=a; M[j]=c; F2,b2=test(M,p)
            if b2: R.append((round(b2[1],1),[x[len(x)//2]["id"] for x in M],2*len(F2.t)-6,round(float(F2.elements(b2[0])["a"]),2),round(float(F2.elements(b2[0])["e"]),3)))
    print(i,j,len(R),"%.0f s"%(time.time()-t0),flush=True)
R.sort(key=lambda r:r[0]); o=json.load(open(D+"/link.json")); o["two_exchanged"]=dict(tested=len(R),best=R[:5],fit_chance_001=int(sum(X2.sf(r[0],r[2])>.01 for r in R))); json.dump(o,open(D+"/link.json","w"),indent=1); print(o["two_exchanged"])

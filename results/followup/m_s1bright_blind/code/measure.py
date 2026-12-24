from ana import *
SP=setpos(); D={k:pickle.load(open(f'p_{k}.pkl','rb')) for k in KS}; A=[D[k]['A'] for k in KS]; B=[D[k]['B'] for k in KS]; N=np.load('null.npz'); C=json.load(open('control.json')); th=C['thr']; out=[]
p=lambda n,x:(1+(n>=x).sum())/(1+len(n))
for s in range(25):
    a=best(A,SP[s],True); b=best(B,SP[s],True); r=dict(set=s,A=a[0],A_shift=a[1:3],A_n=a[3],A_n2=a[4],pA=max(p(N['A_moved'],a[0]),p(N['A_scrambled'],a[0])),B=b[0],B_shift=b[1:3],B_n=b[3],B_n2=b[4],pB=max(p(N['B_moved'],b[0]),p(N['B_scrambled'],b[0])),snA=np.round(a[5],1).tolist(),snB=np.round(b[5],1).tolist())
    r['passA']=bool(a[0]>th['A'] and 2*a[4]>=a[3]); r['passB']=bool(b[0]>th['B'] and 2*b[4]>=b[3]); out.append(r)
    print('%2d A %.2f p %.4f at (%.2f,%.2f) n %d >=2: %d | B %.2f p %.4f at (%.2f,%.2f) n %d >=2: %d %s %s'%(s,a[0],r['pA'],*a[1:5],b[0],r['pB'],*b[1:5],'PASS-A' if r['passA'] else '','PASS-B' if r['passB'] else ''),r['snA'],flush=True)
json.dump(out,open('sets.json','w'),default=float)
for x in 'AB': o=sorted(out,key=lambda r:-np.nan_to_num(r[x])); print(x,'order',[(r['set'],round(r[x],2)) for r in o[:5]])

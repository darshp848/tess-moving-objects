from r7 import *
SE={'a17z':[t for t in T if t[0].startswith('c4d_1704') and t[2]=='z'],'a17rg':[t for t in T if t[0].startswith('c4d_1704') and t[2]!='z'],'j19z':[('c4d_190715_015718',58679.0820,'z'),('c4d_190715_015919',58679.0833,'z')],'a19z':[t for t in T if '190814' in t[0]],'j21g':[t for t in T if '210725_2335' in t[0]],'m21a':[('c4d_210301_075203',59274.32833,'i')],'m21b':[('c4d_210302_064519',59275.28211,'i')]}
L9=[tuple(x[:3]) for x in json.load(open(D11+'pr9.json')) if x[4]]
SE.update({'a14':[t for t in L9 if t[0].startswith('c4d_1403')],'b16':[t for t in L9 if t[0].startswith('c4d_160824')],'c16':[t for t in L9 if t[0].startswith('c4d_160825')]})
f=load(sys.argv[1])
for s in sys.argv[2].split(','):
    try: NN=night(f,SE[s],600)
    except Exception as e: print(s,'failed',repr(e)[:200],flush=True); continue
    pickle.dump(NN,open(D11+f'r8_{sys.argv[1]}_{s}.pkl','wb')); e,n=NN[1],NN[2]; V=np.cov(np.array([e[1:],n[1:]]))+.09*np.eye(2); iv=np.linalg.inv(V); w=np.sqrt(np.linalg.eigvalsh(V)); r=2.6*w[1]+1; g=np.arange(-r,r,.25); A,B=np.meshgrid(g,g); k=iv[0,0]*A*A+2*iv[0,1]*A*B+iv[1,1]*B*B<5.99; A,B=A[k],B[k]; z=NN[0][0]
    q=lambda o:look(z,A+e[0],B+n[0],o); v=q((0,0)); rg=np.random.default_rng(3); ct=[]
    for _ in range(6000):
        if len(ct)>=300: break
        d,a=rg.uniform(15,120),rg.uniform(0,2*np.pi); c_=q((d*np.cos(a),d*np.sin(a))); 
        if np.isfinite(c_).mean()>.5: ct.append(np.nanmax(c_))
    ct=np.array(ct); 
    if not np.isfinite(v).any(): print('==',s,'place masked',flush=True); continue
    j=np.nanargmax(v); print('==',s,[x[0][4:] for x in SE[s]],'place RA %.5f Dec %.5f axes %.1f x %.1f: S/N %.1f at E %.1f N %.1f, masked %.2f; controls median %.1f 99%% %.1f max %.1f p %.3f'%(NN[3][0],NN[4][0],w[1],w[0],v[j],A[j],B[j],np.isnan(v).mean(),np.median(ct),np.percentile(ct,99),ct.max(),(1+(ct>=v[j]).sum())/301),flush=True)

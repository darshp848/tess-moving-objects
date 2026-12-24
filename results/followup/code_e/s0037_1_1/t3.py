from tst import *; f=pickle.load(open(D9+'a3.pkl','rb')); f['g']=c.M(37,tr(X0))
for k,b,mj in (('c4d_190224_080229','z',58538.3357),('c4d_180505_025518','r',58243.1223),('c4d_190712_000349','z',58676.0033),('c4d_210725_233250','g',59420.9817)):
    try:
        for p in test(f,k,b,mj): print('   other nights',others(p[7],p[8],k[4:10]),flush=True)
    except Exception as e: print(k,'failed',repr(e)[:120],flush=True)

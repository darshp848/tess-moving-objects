from fit6 import *; from s3 import G; from s4rep import rep; import json
z=np.load(orb.W+'fit_all0.npz'); G1=G+[(58014.36641,23.835792,-7.187553,.10,'decam')]
A=rep('all + 18 Sep 2017',TR,G1,z['p']); np.savez(orb.W+'fit1.npz',p=A[0],C=A[1])
I=[('c4d_170914_090248 i',58010.37747),('c4d_171030_045329 i',58056.20433),('c4d_171030_045528 z',58056.20571),('c4d_151227_023318 z',57383.10698),('c4d_180921_083548 i',58382.35872)]
with open(orb.W+'out/p5.txt','w') as f:
    for (k,m),o in zip(I,pr(A[0],A[1],[i[1] for i in I])): v=o[2]; f.write('  %s %.5f %.6f %.6f cov %.3f %.3f %.3f sd %.2f %.2f\n'%(k,m,*o[:2],v[0,0],v[0,1],v[1,1],v[0,0]**.5,v[1,1]**.5))
print(open(orb.W+'out/p5.txt').read())

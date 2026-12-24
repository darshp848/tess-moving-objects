"""Cut a list at a G limit; report the pairs. usage: gcut.py in.npz out.npz GMAX pairs.npz"""
import sys,numpy as np,tracklets
z=np.load(sys.argv[1]);g=z['g'];m=21-g/64<=float(sys.argv[3]);d={k:z[k][m] for k in z.files};np.savez(sys.argv[2],**d)
i,j=tracklets.build(d,cap=1_500_000 if m.sum()<4e6 else 600_000);np.savez(sys.argv[4],i=i,j=j);print(sys.argv[2][-8:],'G <',sys.argv[3],'rows',m.sum(),'pairs',len(i))

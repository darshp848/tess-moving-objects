exec(open('cfx.py').read().split("sb=S_[")[0])
r=np.where((X_>-6)&(X_<0))[0][::4]
print('unmasked share by row (across, share, z finite, B row)')
for j in range(0,B.shape[0]):
    x=X_[j*b+b//2]
    if -12<x<14: print(round(x,1),W_[j].mean().round(2),cov[j,200:300].mean().round(2),np.isfinite(z[j]).mean().round(2),m[j*b:(j+1)*b].mean().round(2),bn((~m).astype(float))[j].mean().round(2))

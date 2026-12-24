from pk import *
z=np.load(W+'fitP3.npz'); C=draw(z['p'],z['C'],300); np.save(W+'cloudP3.npy',C)
for y in range(2013,2026):
    q=pred(C,[mj(f'{y}-10-10')],mid=z['p'])[0]; w=np.linalg.eigvalsh(q[2])**.5; print(y,'%.4f %.4f sd %.1f x %.1f'%(*q[:2],w[1],w[0]))

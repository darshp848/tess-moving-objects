import sys, imgs; from concurrent.futures import ThreadPoolExecutor
def g(a):
    n,k=a
    try: imgs.chipfile(k,n); return n,k,'ok'
    except Exception as e: return n,k,repr(e)[:100]
L=[]
for z in sys.argv[1:]:
    e,c=z.split(':'); L+=[('decam-%s-%s'%(e,q),k) for q in c.split(',') for k in ('image','dq')]
with ThreadPoolExecutor(4) as p:
    for r in p.map(g,L): print(*r,flush=True)

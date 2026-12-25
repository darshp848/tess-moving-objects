import sys; from concurrent.futures import ThreadPoolExecutor; from chips import get,TARGET,EMPTY
N=("c4d_210123_033052","c4d_200201_074526","c4d_190214_032327","c4d_190224_051644"); L=[TARGET[n] for n in N]+[x for n in N for x in EMPTY[n]]
with ThreadPoolExecutor(2) as p: list(p.map(lambda x:get(sys.argv[1],*x),dict.fromkeys(L)))

import sys; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive')
import dl
k=sys.argv[1]
try:
    r=dl.q(sys.argv[2],85,1); print(k,len(r)); [print('  ',x) for x in r[:int(sys.argv[3])]]
except Exception as e: print(k,'ERR',str(e)[-300:].replace('\n',' '))

import sys, ls1
def q(s): return ls1.get('https://skyserver.sdss.org/dr16/SkyServerWS/SearchTools/SqlSearch', dict(cmd=' '.join(s.split()), format='csv'), tries=3).text
if __name__ == '__main__': print(q(sys.argv[1])[:int(sys.argv[2]) if len(sys.argv) > 2 else 3000])

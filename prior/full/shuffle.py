from survey import *
def shuffle(sec):
 dest,t,w,q=setup(sec)
 rng=np.random.default_rng(793)
 order=rng.permutation(len(t));out=[]
 tiles=sorted(dest.glob('tile*.json'))
 assert len(tiles)==64,'Finish all survey tiles before control'
 for p in tiles:
  j=json.loads(p.read_text());x,y=j['x'],j['y']
  V,D=geo(w,x,y,t)
  out.append(analyze(tile(q,x,y)[order],D,V,w,x,y,1))
 assert len(out)==64
 (dest/'shuffled.json').write_text(json.dumps(out))
 print(sec,sum(h['passes'] for k in out for h in k['hits']),max(h['score'] for k in out for h in k['hits']))
if __name__=='__main__':shuffle(int(sys.argv[1]))

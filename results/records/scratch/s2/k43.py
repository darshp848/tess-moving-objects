import sys; sys.path.insert(0,'/home/user/tess-moving-objects'); from pathlib import Path; from search import known; known.OUT=Path(sys.argv[4]); K=known.build(*map(int,sys.argv[1:4])); print(len(K))

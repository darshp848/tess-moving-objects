import json,sys
p='/home/user/tess-moving-objects/results/part-c/notes.json';n=json.load(open(p));n[sys.argv[1]]=sys.argv[2];json.dump(n,open(p,'w'),indent=1)

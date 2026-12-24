"""python tools/j/note.py "FIELD RANGE SEARCH X Y" "text" ...  : save my look at a picture"""
import json, sys
from pathlib import Path
f = Path(__file__).with_name('vet.json'); d = json.load(open(f)) if f.exists() else {}; a = sys.argv[1:]
d.update(zip(a[::2], a[1::2])); json.dump(d, open(f, 'w'), indent=1)

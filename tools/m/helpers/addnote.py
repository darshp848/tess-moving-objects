"""addnote.py RUNNING MSG  < lines:  first the table rows (start with |), then peak_notes csv lines, then other lines starting with '- '"""
import sys; sys.path.insert(0,'/home/user/tess-moving-objects/tools/m'); import run_part as q
L=[l.rstrip('\n') for l in sys.stdin if l.strip()]; rows=[l for l in L if l.startswith('|')]; pn=[l for l in L if l.startswith('s0')]; oth=[l for l in L if l.startswith('- ')]
p='tools/m/notes.md'; s=open(p).read(); k='| Field | x, y | z | What |\n|---|---|---|---|\n'; assert k in s
if rows: s=s.replace(k,k+'\n'.join(rows)+'\n',1)
if oth: s=s.rstrip()+'\n'+'\n'.join(oth)+'\n'
open(p,'w').write(s); open('tools/m/peak_notes.csv','a').write(''.join(l+'\n' for l in pn))
q.status(f'Running: {sys.argv[1]}.'); q.push([q.ST,q.NOTE,'tools/m','results/part-b/ident'],sys.argv[2])

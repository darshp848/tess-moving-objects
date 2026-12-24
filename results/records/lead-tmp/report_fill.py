import subprocess,re
s=open('/tmp/report_tpl.md').read()
T=subprocess.run(['date','-u','+%H:%M'],capture_output=True,text=True).stdout.strip()
ans_old=s[s.index("- **One of them is a Centaur"):s.index('"No match" means')]
ans_new="""- **Centaur A14**, a body between Jupiter and Neptune, the kind we set out to find. Thirteen single nights between 2009 and 2026, on three telescopes, show it. A second AI session measured two of them again and could not break it.
- **Centaur A24:** eleven nights between 2014 and 2023. A second session found it again, also in 23 unused images.
- Centaur A29 passed our ground test with three nights. It is weaker.
- Eight objects beyond Neptune also passed and match no list.
- Many other signals are only candidates, and many of those are false.

"""
s=s.replace(ans_old,ans_new)
table="""| Object | Kind; a, q (au) | Seen from the ground | Main doubt | Reviewed |
|---|---|---|---|---|
| **A14** | Centaur; 26.8, 14.9 | 13 nights, 2009 to 2026 | two tests failed; 8 nights rest on one program | yes |
| A24 | Centaur; 22.2, 14.9 | 11 nights | three more nights failed their rule, but show it | @A24@ |
| A29 | Centaur; 17.6, 11.6 | 3 nights | weak second TESS peak; order of rules | yes |
| A1 | beyond Neptune; 45.7, 38.2 | 27 nights, 2004 to 2026 | order of some rules not provable | yes |
| A2 | same; 33.3, 21.2 | 33 nights | brightness differs by 0.5 mag | in part |
| A4 | same; 41.6, 36.3 | 6 nights | jump of 0.9 mag in a day | yes |
| A5 | same; 47.6, 44.5 | 16 nights | only three camera nights pass every clause | yes |
| A13 | same; 68.8, 32.0 | 12 nights | only four of the first nine pass the blind rule | yes |
| A11 | same; 54.3, 35.0 | 16 nights | 13 nights rest on one program | in part |
| A19 | tilted backward (108 degrees); 257, 20.1 | 5 nights, 2018 and 2019 | third night not fully blind | yes |
| A27 | beyond Neptune; 66.2, 35.2 | 10 nights | one TESS sector | yes |
| A3, A21 | beyond Neptune | sums of many images only | no single image shows them | A21 no |
| A8, A9, A10, A15, A16, A18, A20, A23, A30, A31, A32 | mixed | at most one night (A10: two, not blind) | **candidates only** | partly |

A6, A7, A12, A26, A28 and perhaps A17 also have records by other observers. A25 is too weak to judge. For A18 and A20, camera images that should show a point of light show none."""
counts="""| 130 survey fields, z 7.5 or more | Forward | Known objects among them | Reversed |
|---|---|---|---|
| Slow | 423 | 316 | 28 |
| Fast, under 14 pixels per day | 196 | 100 | 33 |
| Fast, 14 and more | 158 | 26 | 18 |"""
rec="""Real objects were counted too: those beyond 4.5 au, on the chip 20 days or more. Down to V 22 the search found 91 of 106 in the fast range and 199 of 248 in the slow range. Brighter than V 21 it missed 6 of 38 and 4 of 64. Some misses are wrong catalogue places: with well-known orbits another session counts 73 of 79 and 182 of 213 (comets left out, 10 of 16 found; that choice was made after the look)."""
import os
A24=open('/tmp/a24').read().strip() if os.path.exists('/tmp/a24') else 'no'
for k,v in dict(A24=A24,TIME=T,FIELDS="130 fields, plus 4 test fields and 23 fields for second looks (some in one speed range only)",RECOVERY=rec,COUNTS=counts,TABLE=table,NB="38",NC="64").items(): s=s.replace(f'@{k}@',v)
s=s.replace('@A24@',A24)
s=s.replace("A6, A7, A12 and A26 were also measured by others.","").replace("The finds are theirs. ","The finds are theirs.")
s=s.replace("**A large part of the links between two sectors, perhaps more than half, is chance.** Only a third sector or a ground image gives them weight.","**Links between two sectors are often chance:** 99 pass our limit where shuffled or reversed lists give 38 to 57. Only a third sector or a ground image gives them weight.")
s=s.replace("Somebody with experience should look at the images of A14 first.","Somebody with experience should look at the images, A14 first.")
s=s.replace("Finished fields were judged again.","Finished fields were judged again. Fields were counted with the code version of their run.")
s=s.replace("Orbit errors come from the fits alone and are too small.","Orbit errors come from the fits alone and are too small, so none are given here.")
assert '@' not in s, re.findall('@.*?@',s)
open('REPORT.md','w').write(s)

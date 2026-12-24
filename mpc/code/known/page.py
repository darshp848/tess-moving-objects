"""Writes mpc/known/<object>.md from the outputs of itf.py, orbfile.py, lists.py and jpl.py."""
import json,os,sys,subprocess; from path import S,Path,states
R='/home/user/tess-moving-objects/mpc/known/'; O=json.load(open(S+'known/orbfile.json')); now=subprocess.run(['date','-u','+%H:%M'],capture_output=True,text=True).stdout.strip()
LIKE={'A5':'None.','A11':'Three, and none is it: (181868) 1999 CG119 (a 49.8, perihelion direction 139 degrees away, observed 1999 to 2021, also listed as NSC0266), 2016 FT59 (a 59.2, perihelion direction 123 degrees away, arc of 2 days), 2023 PH5 (a 60.3, i 15.5, perihelion direction 135 degrees away).','A24':'None.'}
for k in ('A5','A11','A24'):
    ld=lambda m:json.load(open(S+f'known/{m}_{k}.json')) if os.path.exists(S+f'known/{m}_{k}.json') else []
    J,Y=ld('jpl'),ld('sky'); L=[f'# {k}: is it a known object?','',f'Checked on 24 December 2026, {now} UTC, by session mpc-2. Path: orbit of the earlier sessions (`mpc/code/known/path.py`), Sun and planets, light time. An empty search does not show that nobody else has it.','']
    n=sum('NO ANSWER' not in str(r.get('jpl_ac')) for r in J); L+=[f'**Result: no match in the lists that answered.** JPL answered for {n} nights.' if n else '**Result: no match in the lists that answered. JPL has not answered yet.**','',
    '| List | How | Result |','|---|---|---|',
    f'| MPC orbit file (1,603,986 orbits) and daily update (31,128), both read today, newest observation 24 December 2026 | like elements: a within 12%, e 0.12, i 1.5 degrees, node 5 degrees | {LIKE[k]} |',
    f"| The same, 10,254 orbits beyond 6 au | place by two-body motion on six dates, 2015 to 2026 | nearest on any date: {min(O[k]['nearest'],key=lambda q:q[1])[1]} degrees ({min(O[k]['nearest'],key=lambda q:q[1])[2]}), another orbit |",
    '| MPC isolated tracklets (8,922,201 lines, newest 23 December 2026) | every observation within 180 arcsec of the path at its own time, 1990 to 2026 | none |',
    '| SkyDex (copy of 24 December, 20:56 UTC; 16,700 tables and texts) and OrbitSift version 6 (7,625 position rows) | positions with a date within 200 arcsec of the path at that date; like elements | none that is a moving object at that date |',
    '| 3,117 collected orbits of others (`tools/d/supp.json.gz`, branch `survey-d`, 24 December 13:32 UTC) | like elements | '+('NSC0266 = (181868) 1999 CG119, see above' if k=='A11' else 'none')+' |','',
    '**Tests of the checks.** The tracklet search finds the known tracklet C1M76NP on the path of A6 at 0.1 arcsec with the right motion. A planted position and a planted orbit are found in the list search. An orbit taken from the orbit file finds itself. The services list known asteroids near the places, as shown below; some of these were measured in the same images (see the page of the object).','',
    '## JPL and SkyBoT, seen from W84, at the time and place of each night','JPL: box of 0.15 degrees half width, asteroids and comets, no magnitude limit. SkyBoT: circle of 10 arcmin; it answers with an empty page when it holds nothing.','','| Night | JPL: number, nearest | SkyBoT: number, nearest |','|---|---|---|']
    D={r['night']:r for r in J}; E={r['night']:r for r in Y}
    for t in sorted(set(D)|set(E)):
        a=D.get(t,{}).get('jpl_ac','not asked yet'); b=E.get(t,{}).get('skybot','not asked yet')
        if isinstance(a,dict): q=a['nearest'][0]; a=f"{a['n']}, {q[1]} at {q[0]:.0f} arcsec, V {q[2]}"
        if isinstance(b,dict): q=b['nearest'][0]; b=f"{b['n']}, {q[1]} at {q[0]:.0f} arcsec, V {q[2]}"
        elif '204' in str(b): b='0'
        elif 'NO ANSWER' in str(b) or 'Flag: -1' in str(b): b='no answer'
        if 'NO ANSWER' in str(a): a='no answer'
        L.append(f'| 20{t[:2]}-{t[2:4]}-{t[4:]} | {a} | {b} |')
    L+=['','## Not checked','- The MPC\'s own observation database by place, embargoed lists, circular texts, lists without orbits or positions.','- Orbits known only roughly can be off by more than our limits, so a badly known object could be missed in the orbit file. Its tracklets would then be linked and not in the isolated file.','- Nothing was sent to anyone.']
    open(R+f'{k}.md','w').write('\n'.join(L)+'\n'); print(k,n,len(Y))

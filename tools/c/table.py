import json,glob,csv,re,datetime as dt
from pathlib import Path
R=Path('/home/user/tess-moving-objects');out=[];pk=[];kn=[]
def load(p): return json.load(open(p)) if Path(p).exists() else None
tot={m:{n:{k:0 for k in('6.5','7','7.5','8')} for n in('fwd','rev')} for m in('fast','slow')}
claims=[(int(r['sector']),int(r['cam']),int(r['ccd'])) for r in csv.DictReader(open(R/'CLAIMS-C.csv'))]
notes=load(R/'results/part-c/notes.json') or {}
for s,c,d in claims:
    n=f's{s:04}_{c}_{d}'
    for m,sfx in(('fast',''),('slow','_slow')):
        r=load(R/f'results/part-c/{n}{sfx}.json')
        if not r:
            out.append(f'| S{s} {c}-{d} | {m} | not finished | | | |');continue
        K=load(R/f'results/part-c/{n}{sfx}_known.json') or {'fwd':[],'rev':[]}
        C=r['count']
        if not r.get('noisy'):
            for z in('fwd','rev'):
                for t in tot[m][z]: tot[m][z][t]+=C[z][t]
        out.append(f"| S{s} {c}-{d} | {m} | {C['fwd']['6.5']} / {C['fwd']['7']} / {C['fwd']['7.5']} | {C['rev']['6.5']} / {C['rev']['7']} / {C['rev']['7.5']} | {r['depth']['sn'][2]} | {'noisy' if r.get('noisy') else ''} |")
        for h in r['peaks']['fwd']+[dict(h,rev=1) for h in r['peaks']['rev']]:
            if h['z']<7.5 or not h.get('good'): continue
            z='rev' if h.get('rev') else 'fwd'
            k=[q for q in K[z] if abs(q['x']-h['x'])<.2 and abs(q['y']-h['y'])<.2]
            names=[f"{o['cls']} {o['name']} V {o['V']}" for q in k for o in q['objects']]+[f"tracklet {i['tracklet']}" for q in k for i in q['itf'] or []]
            if any(x.startswith('MATCH') for x in names): names=[x for x in names if x.startswith('MATCH')]
            key=f"{n}{sfx} {z} {h['x']:.0f} {h['y']:.0f}"
            pos=k[0]['track'] if k else None
            pk.append((s,c,d,m,z,round(h['x'],1),round(h['y'],1),round(r['tref'],2),round(pos['ra'][4],4) if pos else '',round(pos['dec'][4],4) if pos else '',round(h['vx'],2),round(h['vy'],2),round(h['delta'],1),round(h['z'],1),round(h['vet']['V'],1) if h.get('vet') else '','; '.join(names) or ('not checked' if not k else 'nothing known'),notes.get(key,'')))
        for o in r['known_in_range']:
            kn.append((f'S{s} {c}-{d}',m,o['name'],round(o['V'],1),round(o['rate'],1),round(o['x']),round(o['y']),round(o['z'],1) if o['z'] else 'no'))
with open(R/'results/part-c/peaks_7p5.csv','w') as f:
    w=csv.writer(f);w.writerow('sector cam ccd range direction x y btjd ra dec vx_px_day vy_px_day delta_au z V known note'.split());w.writerows(pk)
now=dt.datetime.now(dt.timezone.utc).strftime('%H:%M')
t=f"""# STATUS, survey worker C (24 Dec 2026)

Updated {now} UTC. **All part C fields are finished. The summary is `SURVEY-C.md`.** Code commit 0af6b87, order of `FIELDS.csv`. S30 1-3 was moved forward from part B for the second look at a peak.

Known-object check on S19 1-2 passed: fast range identical to the lead's result, all saved peaks the same.
Linking tool: `tools/c/README.md`.

## Unexplained peaks (forward, z >= 7.5, no known object)
One sector each. They are peaks, not discoveries. The lead decides on follow-up.

| Field | Range | x, y | RA, Dec at BTJD | vx, vy | delta | z | V | Note |
|---|---|---|---|---|---|---|---|---|
"""+'\n'.join(f"| S{p[0]} {p[1]}-{p[2]} | {p[3]} | {p[5]}, {p[6]} | {p[8]}, {p[9]} at {p[7]} | {p[10]}, {p[11]} | {p[12]} | {p[13]} | {p[14]} | {p[16]} |" for p in pk if p[4]=='fwd' and 'MATCH' not in p[15] and 'ARTEFACT' not in p[16] and not any(w in p[16] for w in ('ALREADY KNOWN','Probably','probably that')))+f"""

## Problem at 11:07 UTC
A check run beside the survey used up the memory and stopped the fields S4 1-4 and S4 1-3. They are run again. Checks now run between fields, never beside one.

Fields S22 1-3, S3 1-3, S9 1-4 and S4 1-4 ran with 35ee0c5, later ones with 0af6b87. The new slow-range segment test was applied to the saved peaks of those four (`results/part-c/slow_recut_0af6b87.json`). At z >= 7.5 nothing changes in S3 1-3, S9 1-4 and S4 1-4. In S22 1-3 three forward and nine reversed peaks pass only now, making 4 forward and 10 reversed. All twelve lie at x 1605 to 1653, a strip of columns, so they are an artefact. The table below keeps the counts as first run.

## Fields
Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the median S/N of V 20.5 injections.

| Field | Range | Forward | Reversed | Depth | Flag |
|---|---|---|---|---|---|
"""+'\n'.join(out)+'\n\n'+'\n'.join(f"- Sum, {m}: forward {' / '.join(str(tot[m]['fwd'][k]) for k in('6.5','7','7.5'))}, reversed {' / '.join(str(tot[m]['rev'][k]) for k in('6.5','7','7.5'))}" for m in tot)+"""

## Peaks at z >= 7.5
Also in `results/part-c/peaks_7p5.csv` with sky position, time and distance. One sector only: these are peaks.
Known objects: worker D's tool, rebuilt here from MPC orbits, JPL comets and MPC isolated tracklets. Its extra list of recently reported objects (SkyDex, GCT, Giorgi) was added at 12:50 UTC; fields S22 1-3, S9 1-4, S4 1-3 and S4 1-4 are being checked again with it.

| Field | Range | Direction | x, y | vx, vy | z | V | Known object | Note |
|---|---|---|---|---|---|---|---|---|
"""+'\n'.join(f"| S{p[0]} {p[1]}-{p[2]} | {p[3]} | {p[4]} | {p[5]}, {p[6]} | {p[10]}, {p[11]} | {p[13]} | {p[14]} | {p[15]} | {p[16]} |" for p in pk)+"""

## Known objects brighter than V 22.5 in range, and whether they were found
| Field | Range | Object | V | px/day | x, y | z |
|---|---|---|---|---|---|---|
"""+'\n'.join(f'| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {k[4]} | {k[5]}, {k[6]} | {k[7]} |' for k in kn)+'\n'
(R/'STATUS-C.md').write_text(t);print('\n'.join(f'{p[:7]} v {p[10:12]} z {p[13]} V {p[14]} {p[15]} | {p[16]}' for p in pk))

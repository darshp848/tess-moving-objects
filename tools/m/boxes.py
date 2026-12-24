"""Which peaks of a finished field (z >= 6.5) lie in the boxes the linking desk wrote for it? boxes.py sSSSS_C_D   (BOXES.csv on origin/linker)"""
import csv, json, re, subprocess, sys
n = sys.argv[1]; s, c, d = int(n[1:5]), n[6], n[8]; t = subprocess.run(['git', 'show', 'origin/linker:BOXES.csv'], capture_output=True, text=True).stdout.splitlines(); seen = set()
for r in csv.DictReader(t):
    m = re.findall(r'\d+', r['field'])
    if [int(v) for v in m[:3]] != [s, int(c), int(d)] or (r['peak'], r['range']) in seen: continue
    seen.add((r['peak'], r['range'])); f = f'results/part-b/{n}{"_slow" if r["range"] == "slow" else ""}.json'; J = json.load(open(f)); hit = []
    for h in J['peaks']['fwd']:
        v = (h['vx'] ** 2 + h['vy'] ** 2) ** .5
        if h['good'] and h['z'] >= 6.5 and float(r['x_lo']) - 15 <= h['x'] <= float(r['x_hi']) + 15 and float(r['y_lo']) - 15 <= h['y'] <= float(r['y_hi']) + 15 and float(r['speed_lo']) - .5 <= v <= float(r['speed_hi']) + .5: hit.append((round(h['z'], 1), round(h['x']), round(h['y']), round(v, 2), [k['name'] for k in h.get('known', [])]))
    print(f"{r['peak']} z {r['peak_z']} share {r['share_on_ccd']} box x {r['x_lo']}-{r['x_hi']} y {r['y_lo']}-{r['y_hi']} speed {r['speed_lo']}-{r['speed_hi']} {r['range']}:", hit or 'nothing at z >= 6.5')

// Runs the unchanged function on local files only. No server, no network. usage: bun ts_run.ts NAME
import { runRealTessShiftAndStack } from '/home/user/gastonheinz/tess-tno-shift-stack/src/server/tessShiftStack.ts';
import { readFileSync, writeFileSync } from 'node:fs';
const n = process.argv[2]; const L = JSON.parse(readFileSync(`/opt/b/search/ts/${n}_list.json`, 'utf8')); const c0 = process.cpuUsage(); const w0 = performance.now(); const out: any[] = [];
for (const q of L) {
  try { const r: any = runRealTessShiftAndStack(readFileSync(`/opt/b/search/ts/${n}_${q.name}.zip`)); for (const k of ['bestMap', 'half1Map', 'half2Map', 'starTemplate', 'velocityGrid']) delete r[k]; out.push({ ...q, r }); }
  catch (e: any) { out.push({ ...q, error: String(e.message) }); }
}
const u = process.cpuUsage(c0); writeFileSync(`/opt/b/search/ts/${n}_out.json`, JSON.stringify({ cpu: (u.user + u.system) / 1e6, wall: (performance.now() - w0) / 1e3, rss_mb: process.memoryUsage().rss / 1e6, out }));
console.log(n, out.length, 'errors', out.filter((o) => o.error).length, out.find((o) => o.error)?.error);

"""Puts RESULT.md together: result_head.md, COUNTS.md, result_tail.md, with the values from result_values.json."""
import json, time; from pathlib import Path
P = Path(__file__).resolve().parent; V = json.load(open(P / 'result_values.json')); t = (P / 'result_head.md').read_text() + '## Counts, forward and reversed\n' + (P / 'COUNTS.md').read_text() + '\n' + (P / 'result_tail.md').read_text()
V['STAMP'] = time.strftime('%d December %Y, %H:%M UTC.', time.gmtime())
for k, v in V.items(): t = t.replace(f'@{k}@', v)
assert '@' not in t.replace('@10', ''), [l for l in t.split('\n') if '@' in l]
(P / 'RESULT.md').write_text(t); print(len(t.split()), 'words')

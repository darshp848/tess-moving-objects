"""Build main.pdf, list problems, render pages to pages/ and make contact sheets. Usage: build.py [first last]"""
import glob, os, re, subprocess, sys
from PIL import Image
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = os.path.dirname(os.path.abspath(__file__)) + '/pages/'; os.makedirs(O, exist_ok=True)
run = lambda *a: subprocess.run(a, cwd=P, capture_output=True, text=True, encoding='utf-8', errors='replace')
run('pdflatex', '-interaction=nonstopmode', 'main.tex'); b = run('bibtex', 'main').stdout; print('\n'.join(l for l in b.splitlines() if 'arning' in l or 'rror' in l))
q = open(P + '/main.bbl', encoding='utf-8').read(); open(P + '/main.bbl', 'w', encoding='utf-8', newline='\n').write(q.replace('\\bibitem[{ {', '\\bibitem[{{'))   # stray space of the style file
for _ in range(2): t = run('pdflatex', '-interaction=nonstopmode', 'main.tex').stdout
log = open(P + '/main.log', encoding='utf-8', errors='replace').read()
print('\n'.join(l[:160] for l in log.splitlines() if re.search(r'^!|undefined|Overfull \\hbox \((?:[5-9]|\d\d)|stuck|Rerun', l))); print(re.search(r'Output written.*', log)[0])
a, z = (sys.argv[1:] + ['1', '99'])[:2] if len(sys.argv) > 2 else ('1', '99')
for f in glob.glob(O + '*.png'): os.remove(f)
run('pdftoppm', '-r', '75', '-png', '-f', a, '-l', z, 'main.pdf', O + 'p'); F = sorted(glob.glob(O + 'p-*.png'))
for s in range(0, len(F), 3):
    ims = [Image.open(f) for f in F[s:s + 3]]; w, h = ims[0].size; W = Image.new('RGB', (w * len(ims), h), 'white')
    for i, m in enumerate(ims): W.paste(m, (i * w, 0))
    W.save(O + f'sheet{s // 3}.png')
print(len(F), 'pages rendered')

"""One-off label fixes to draw_orbits.py; every old text must occur exactly once."""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
r("'TESS': '#257de0'}", "'TESS': '#6a4ce2'}"); r("'TESS': 'o'}", "'TESS': '^'}")
r("dashed=False, step=5):", "dashed=False, step=5, top=(), bar=(.05, .05), names=None):")
r("a.text(0, -r, nm,", "a.text(0, r if nm in top else -r, nm,")
r("'Close-up of the dotted box: each mark is one night'", "'Close-up of the dotted box' + ('' if names else ': each mark is one night')")
i = s.index("    v = P[-1][:2] - P[0][:2]"); j = s.index("    G = {}\n"); s = s[:i] + """    v = P[-1][:2] - P[[i for i, n in enumerate(N) if n['date'][:4] != N[-1]['date'][:4]][-1]][:2]; v = v / np.linalg.norm(v); q = np.array([-v[1], v[0]]); q = q if q[0] * side < 0 else -q; e = P[-1][:2] + q * (y1 - y0) * .05
    b.annotate('', xy=e + v * (y1 - y0) * .05, xytext=e - v * (y1 - y0) * .05, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.6)); b.text(*(e + q * (y1 - y0) * .03), 'moving\\nthis way', fontsize=9, color=INK2, ha='right' if side > 0 else 'left', va='center')
""" + s[j:]
r("f'{yr}: {d}', fontsize=10", "names[yr] if names else f'{yr}: {d}', fontsize=10")
r("bx = x0 + w * .05 if side > 0 else x1 - w * .05 - step; by = y0 + h * .05;", "bx = x0 + w * bar[0]; by = y0 + h * bar[1];")
r("b.text(bx + step / 2, by + h * .015,", "b.text(bx, by + h * .015,"); r("color=INK2, ha='center', va='bottom')\n    H", "color=INK2, ha='left', va='bottom')\n    H")
r("'About 42 times farther from the Sun than Earth, beyond Neptune.", "'About 42 times as far from the Sun as Earth, beyond Neptune."); r("(-47, -24, -12.5, 14)", "(-46.5, -20, -13, 14)")
r("'Now about 25 times farther from the Sun than Earth, moving outward.", "'About 25 times as far from the Sun as Earth in late 2024, and moving outward.")
r("(14, 34, -7.5, 16), 1,", "(13, 34, -7.5, 17), 1,"); r("Still being reviewed.\\n' + COMMON)", "Still being reviewed.\\n' + COMMON, top=('Jupiter', 'Saturn', 'Uranus'), bar=(.04, .62))")
r("'About 17 to 19 times farther from the Sun than Earth, moving", "'About 17 to 19 times as far from the Sun as Earth, moving")
r("dashed=True, step=1)", "dashed=True, step=1, names={'2018': '23 May 2018, weak', '2019': 'May 2019, TESS Sector 11', '2021': 'April 2021, TESS Sector 37'})")
r("m = im.size[0] * (1 - 15 / 24) / 2", "m = im.size[0] * (1 - 13.4 / 24) / 2"); r("X0[i] + 2, Y0[j] + 2, X0[i] + 182, Y0[j] + 182", "X0[i] + 10, Y0[j] + 10, X0[i] + 174, Y0[j] + 174")
r("The circle marks the object in each image; the small blue cross is where the orbit put it.", "Blue circle or blue cross: where the orbit says it should be. Red circle: where it was measured.")
r("15 arcseconds wide, about 1/120 of the full Moon.", "about 13 arcseconds wide, 1/130 of the width of the full Moon.")
open(sys.argv[1], 'w', encoding='utf-8').write(s); print('fixed')

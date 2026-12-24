"""Second round: TESS color that passes the color check, Sector 11 path tied to the two careful fits (cloud and Astra), and a current footnote."""
def patch(f, pairs):
    s = open(f, encoding='utf-8').read()
    for a, b in pairs: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(f, 'w', encoding='utf-8').write(s); print('fixed', f)
patch('draw_orbits.py', [("'TESS': '#6a4ce2'}", "'TESS': '#ec4647'}"),
    ("Path from two TESS signals only (each the middle of about four weeks of images). The hollow night is where the path puts it, not a clear sighting. Astra and Fable are still checking it.",
     "The path rests on two TESS signals, each a sum of about four weeks of images. The hollow night is where the path puts it, not a clear sighting. Fable is still checking it.")])
patch('orbit_data.py', [("    return np.array(o)\n", "    L = elements(y0[:3], y0[3:])[0]; o += [(L['e'] - 1.004) / .004, (L['q'] - 16.71) / .06]                                                 # tie to the careful fits (cloud: 1.004, 16.70; Astra: 1.004, 16.71)\n    return np.array(o)\n"),
    ("misfit %.2f for 2 spare numbers", "misfit %.2f for 4 spare numbers")])

"""Writes SECOND.md from the locked files and the orbit files."""
import json; D="/home/user/tess-moving-objects/open/second/"; J=lambda f:json.load(open(D+f))
A,B=J("measured.json"),J("measured_T.json"); O={o:J(f"orbit_{o}.json") for o in "PQT"}; X=J("extra.json"); s=[]; w=s.append
w(f"""# Second program: objects P, Q and T measured again
Rule 8 of `open/RULES.md`. Written 2026-12-25 by a session that got only image names and rounded places. **No astronomer has checked this. Nothing was sent to anyone.**
Measurements locked and pushed before any orbit was fitted: P and Q {A['locked_utc']} UTC, T {B['locked_utc']} UTC. The first program's files (`open/pred/C17.md`, `C76.md`, `C73.md`) were read after the locks and after the orbit fits.

## Result in short
| Object | Images with a star-like source (S/N 5 or more, empty on two other nights) | One orbit? | Distance from the Sun | Orbit |
|---|---|---|---|---|""")
for o,n in(("P","9 of 9, 7 nights"),("Q","9 of 9, 9 nights"),("T","5 of 6, 3 nights; the sixth has S/N 4.6")):
    q=O[o]; e=q["elements"]; f=lambda k,d:f"{e[k][0]:.{d}f} +- {e[k][1]:.1g}"; d=2 if o=="T" else 4
    w(f"| {o} | {n} | chi2 {q['chi2']} for {q['dof']}, chance {q['chance']:.2f} | {f('r_helio',3 if o!='T' else 2)} au | a {f('a',4 if o!='T' else 1)}, e {f('e',4 if o!='T' else 3)}, i {f('i',4 if o!='T' else 2)}, q {f('q',4 if o!='T' else 2)} |")
w("""
**Doubts beside this:** the places were given to me, so I tested these sources, not the whole search; I cannot say how often a wrong chain would turn up by chance. I used the same public pixels and mostly the same star catalogue as the first program. T rests on three nights within 8 days, so its a is loose.

## Measurements
Star shape from up to 60 stars of the chip. S/N = brightness over the scatter at 300 empty places; second number: from 150 planted copies. Width 1 = a star; range = 95% of planted copies. Empty checks: S/N at the same place on other images, with the S/N the object would have had. RA and Dec in degrees (ICRS), tied to Gaia DR3 with proper motions. Errors in arcsec.
| | Image | RA | Dec | Error | S/N | Mag | Width (range) | Empty checks: found / expected |
|---|---|---|---|---|---|---|---|---|""")
for q in A["measurements"]+B["measurements"]:
    ex=", ".join(f"{e['band']} {e['sn']:.1f}/{e['expected_sn']:.0f}" for e in q["empty"] if e.get("expected_sn",0)>0)
    w(f"| {q['object']} | {q['name'][4:]} {q['ccd']} | {q['ra']:.6f} | {q['dec']:.6f} | {q['err_as'][0]:.2f} x {q['err_as'][1]:.2f} | {q['sn']:.1f} / {q['sn_planted']:.1f} | {q['band']} {q['mag']:.2f} +- {q['mag_err']:.2f} | {q['width']:.2f} ({q['width_planted'][0]:.2f}-{q['width_planted'][2]:.2f}) | {ex} |")
w("""
- No flagged pixel within 3 pixels of any source. No sign of a cosmic ray: none is sharper than a star by more than the planted copies.
- Weak or not clean: **Q 3 July 2023 z** has S/N 5.0, or 4.9 from the copies, just at the limit. **T 16 February 2021 r** has S/N 4.6 and is not counted. **Q 4 September 2024 r** (1.38) and **P 7 March 2019 g** (1.20) are a little wider than 95% of the copies, still inside 0.7 to 1.4. T 31 January g has width 1.41, inside its own wide range.
- Neighbours: Q 31 July 2023 z lies 4.5 arcsec from a fixed galaxy; Q 19 November 2020 g lies 4.9 arcsec from a star ten times brighter; T 31 January 2021 g lies 3.5 arcsec from a fixed source. None is blended.
- P 5 November 2018 z: the z image of another night is too shallow (expected S/N 2.7). The empty check rests on r and g.
- Magnitudes rest on 4 to 30 Pan-STARRS stars, without colour term. For 17 July 2023 I used the star list of the field 0.07 degrees away, because the server did not answer. For the image of 14 November 2018 one empty check was exchanged before the lock, because its place was off the chip.
- One choice was changed before the lock: my program first took the brightest source, which on 31 July 2023 was the galaxy 4.2 arcsec away, and for T 31 January g a fixed source 3.5 arcsec away. It now takes the brightest within 3 arcsec, as the task says.

## Orbits
Own code: Sun, Venus, Earth+Moon, Mars and the giant planets from DE440s, light time, Cerro Tololo. Test on the known object 20000 Varuna (JPL Horizons places at the times of P, 0.05 arcsec noise): a 42.83 +- 0.03, JPL 42.82; i 17.214 +- 0.004, JPL 17.216. The fits were started from nine distances, 2.5 to 90 au. For Q the start at 5 au stuck in a nonsense solution; all others gave the same orbit.
| | Epoch (JD TDB) | a | e | i | node | peri | perihelion date (JD) |
|---|---|---|---|---|---|---|---|""")
for o in "PQT":
    e=O[o]["elements"]; w(f"| {o} | {O[o]['epoch_jd_tdb']} | "+" | ".join(f"{e[k][0]:.5g} +- {e[k][1]:.1g}" if k in("a","e") else f"{e[k][0]:.3f} +- {e[k][1]:.2g}" for k in("a","e","i","node","peri","Tp_jd"))+" |")
w("""
Distance from the Sun is for the epoch. Errors come from the fit; 40 fits with places moved by their errors gave the same sizes (`mc.json`). They are formal errors: they do not hold a shared shift of the star catalogue or an error of the model.

Each night left out and predicted from the others (arcsec, measured minus predicted):
| | Night (MJD) | Images | Miss RA, Dec | Error of the prediction | Chance |
|---|---|---|---|---|---|""")
for o in "PQ":
    for l in O[o]["leave_one_night"]: w(f"| {o} | {l['night_mjd']} | {l['n']} | {l['miss_ra']:+.2f}, {l['miss_dec']:+.2f} | {l['pred_err'][0]:.2f} x {l['pred_err'][1]:.2f} | {l['chance']:.2f} |")
t=X["T_predict_weak_image"]; a=X["T_all_six"]
w(f"""
The largest miss is 0.43 arcsec (P, March 2019, prediction error 0.51 x 0.25). For nights with two images the table gives the first one; the chance uses both.
**T:** two nights do not fix an orbit, so no night was left out. The weak image of 16 February was not in the fit. The fit predicts it to {t['pred_err'][0]} x {t['pred_err'][1]} arcsec; the source is {t['miss'][0]:+.2f}, {t['miss'][1]:+.2f} off (chance {t['chance']}). With all six: chi2 {a['chi2']} for {a['dof']}, a {a['elements']['a'][0]:.2f} +- {a['elements']['a'][1]:.2f}, q {a['elements']['q'][0]:.3f} +- {a['elements']['q'][1]:.3f}. This helps, but a source of S/N 4.6 stays weak.

## Other explanations
- **Fixed star, galaxy or variable:** no for all three. Each place is empty on other nights, and the sources follow one orbit over 142 days (P), nearly 4 years (Q) and 8 days (T).
- **Main belt:** no single orbit at 1.5 to 4 au fits. For T the best chi2 with the distance held is 31,536 at 3 au and 3,575 at 4 au, against 0.7. For P and Q such fits end at chi2 over a billion. These held fits may not have reached their lowest point; the free fits from starts at 2.5 au all left the main belt.
- **T as a Jupiter Trojan:** T is 5.17 au from the Sun, so this had to be asked. With a held at 5.2 au the best chi2 I found is 5,620 against 0.7 for the free fit. Not a Trojan orbit. T is near its perihelion on a long, stretched orbit.
- **A mix of different asteroids:** very unlikely for P and Q, because every night is predicted by the others to about 0.3 arcsec or better in most cases. For T it is less well tested: three nights. I did not measure the chance rate.
- **Brightness:** reduced to 1 au the values of P spread over 0.6 mag, of Q over 0.5, of T over 0.35, with assumed colours. For P the spread is larger than the errors; phase or rotation may cause it, not tested.
- JPL orbit database, asked 2026-12-25: no object near the a, e and i of P, Q or T. I did not check single-night reports, the newest lists, or comets by position.

## Compared with the first program (read after the lock)
| | Images compared | Size of the difference | Orbits |
|---|---|---|---|
| P | 9 | 0.01 to 0.13 arcsec | a 15.26 here, 15.24 there; i 20.274 both; q 6.363 and 6.364 |
| Q | 7 | 0.10 to 0.25 arcsec | a 44.03 here, 44.00 there; i 19.415 and 19.418; q 27.583 and 27.58 |
| T | 5 | 0.05 to 0.21 arcsec | a 15.6 here, 15.69 there; i 18.95 and 18.96; q 5.09 both |

All 21 are the same sources. Mid times agree within a second. All differences are inside 1.3 sigma of the joint errors.
**What disagrees:**
1. **Q, the five images of 2023:** the first program's places are shifted, in four of them by 0.22 to 0.25 arcsec, always the same way (mine are 0.15 to 0.20 east and 0.15 to 0.18 south). On the chip of 17 July the plate solution in the image header is itself off from Gaia by 0.18 east and 0.16 south. So the first program probably uses the header solution, or older star places, without a full correction. The mean proper motion of the stars explains only about 0.04 and 0.06. It should be mended before places are reported. The orbit hardly changes.
2. **Q, 3 July 2023 z:** the first program finds it stretched (axis ratio 2.2). My width is 0.88 and normal for its S/N, but I fitted one width for all directions, so I did not test the stretch.
3. **Q, 24 August 2024 i:** 21.84 +- 0.13 here, 22.1 there.
4. **T, 16 February 2021 r:** S/N 4.6 here, 5.9 there with a bad shape. Both do not count it.
5. The two Q images of November 2020 had no place in the files I read, so they were not compared.

## Files
`measured.json`, `measured_T.json` (locked), `orbit_P.json`, `orbit_Q.json`, `orbit_T.json`, `extra.json`, `mc.json`, `images_P.png`, `images_Q.png`, `images_T.png` (left: the image; right: empty checks; 16 arcsec wide, chip directions, circle at the measured place), `code/`.""")
open(D+"SECOND.md","w").write("\n".join(s)+"\n"+open(D+"code/sec_u.txt").read()+open(D+"code/sec_v.txt").read()+open(D+"code/sec_w.txt").read()+open(D+"code/sec_x.txt").read()+open(D+"code/sec_y.txt").read())

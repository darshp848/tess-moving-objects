# A14: does every image agree, not only the ones where something was found?

Written 25 December 2026. Work on branch `a14-blind`, push there only. **You send nothing to anyone.**

A11 has been reported. A14 has not. Its 29 positions fit one orbit, but the link between December 2009 and December 2018 needs five faint Pan-STARRS images of 2012 and 2013 or three faint images of 2021 (`mpc-final-2/RESULT.md` on branch `mpc-final-2`, `second/RESULT.md` on branch `second-1`). Those images were chosen because something was seen in them, and the sources are brighter than they should be. A second image of 24 October 2012 shows only S/N 2.6 where 6 is expected. So the link may rest on noise that was picked.

## The question
Do the clear detections of 2009 (CFHT) and 2018 (Bok) belong to one object? Decide it with **all** public single images of the years between and after, taken without looking first at whether something is there.

## The work
1. **Orbit without the faint images.** Fit the positions of 2009 and 2018 only. Along the weak direction this leaves a strip of about 1 arcminute in the years between. Give the strip as a one-number family of orbits (shift s in arcsec at a fixed date).
2. **List all images** in which that strip lies, before opening any: Pan-STARRS single exposures (all filters, 2009 to 2015; the archive's DR2 warps), and, if time is left, ZTF public images of 2018 to 2024. Push the list. Leave an image out only for a reason that is written down before it is measured (mask, chip edge, star or galaxy at the place in the deep stack).
3. **Forced brightness.** In every image measure the brightness and its error at the predicted place for each s, in steps of at most 0.25 arcsec over the strip and 30 arcsec beyond it on both sides. Remove fixed stars with the stack of other nights where that helps.
4. **Add up** over all images with weights fixed beforehand, for each s. The object at one place on the strip should give one peak, at the brightness that CFHT and Bok give (convert the filters; say how). Give the sum also **without the five accepted Pan-STARRS images**: this is the clean number, because nobody picked the rest.
5. **How often by chance?** Repeat with at least 200 decoys: the same images, the strip moved sideways by 5 to 60 arcsec. Also plant false objects of the expected brightness into the images and see how often they are found.
6. **Verdict by rules that you push before step 3:** for example "linked" if the clean sum peaks within 1 arcsec of the place of the accepted link, with a height that fewer than 1 in 200 decoys reach and a brightness within a factor of 1.6 of the expected one; "not linked" if planted objects are found in at least 90 percent of the cases and A14 is not; otherwise "open". Fix the numbers yourself, before you measure.

Do not use the TESS or ZTF sums or an orbit made with them, except at the very end for one comparison, marked as such.

## A second, small job at the end
Repeat the strict check against known objects for A11 with its new positions (`assistant/report/mpc-final/TMOA11.psv` on `main`), with the programs of branch `identity-3`. The old check used an uncertain orbit of A11 and is weak.

## Output
`a14-blind/RESULT.md`: the verdict in the first line (linked, not linked or open), the clean number, the decoys, the planted objects, a table of all images with the measured and the expected brightness, and what was not done. A reviewer on the Fable model gets data and code, not your conclusion. If A14 turns out not to be one object, or A11 to be a known one, push `ALERT.md` at once.

Plain words. No astronomer has checked this work; say so. No personal data, no local paths. Contact nobody, publish nothing.

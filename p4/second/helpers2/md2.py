import os
B = os.path.dirname(os.path.abspath(__file__)); T, R, I = open(B + '/tables.txt').read().split('\n@@\n')
open(B + '/../SECOND2.md', 'w').write('''# Second, blind measurement of 18 more regions (R31 to R48)

Date: 25 December 2026. The measurer was not told which regions hold something, or what object this is about. Only the files of this folder were read. Nothing was sent to anyone. A source accepted here passed fixed rules on one image. It is not a confirmed object.

## What was done
- Same program (`measure2_wide.py`), rules and limits as for the first list. See `SECOND.md` for the method.
- Four images are viewer chips. Up to 4 chips of other nights were probed for each source of S/N 5 or more. Pan-STARRS DR2 and the Legacy Surveys DR10 catalogue were asked too.
- Two images are raw DECam chips (30 s, r). They were read with the reader of the program: overscan, gain, no flat, and the bad mask of the program, as no flag map exists.
- The scripts of this run are in `round2/`.
- R48 lies within 30 pixels of a chip corner, where the program stops. It was searched in one more run, centred further in, with a wider radius (24 arcsec) that covers the whole region. Only sources within the region were kept. This is an addition to the program.

## The two raw frames cannot be used
Both raw frames are far out of focus. Each star is a ring about 10 arcsec wide. The program tied only 3 Gaia stars, and 15 are needed. Those 3 are probably chance matches. So no source, limit or star width is valid for R32, R34, R42, R44, R45 and R46. This is not a statement that nothing is there. The cosmic-ray check was not needed, as no source was kept.

A rough match of 7 bright rings per frame to Gaia (G 11.5 to 15.5) agrees with the header places used here to about 10 pixels. By it, only R42 and R46 fall on the chips. The other four are off the chip. From the light spread over the ring, a guess of the depth is magnitude 18. This was not measured.

## Result by region
Errors are the total error (centroid from 60 planted copies, plus the Gaia tie). Magnitudes are on the Gaia G scale, without a colour term. Width is relative to the stars.

''' + T + '''

## Rejected sources of S/N 5 or more

''' + R + '''

## Image numbers

''' + I + '''

## Doubts
- R48: the source is 19 pixels from the chip edge. The nearest flagged pixel is 6.4 pixels away. The fit box is on the chip. Chip edges can shift places by an amount that the error given here does not include. Gaia stars lie on one side of it only.
- R35: a fixed star lies 3.7 arcsec away. The two were fitted together.
- R33: Pan-STARRS has two single detections, 0.6 and 1.5 arcsec from the place, not repeated and not in the stack. The other-night chips show nothing there above 2.9.
- R43: a peak of S/N 4.64 lies at 341.86575, 7.35480. It is below the limit of 5 and its shape is not that of a star, so it is not accepted. It is 0.4 arcsec from the accepted source of R33. That image was taken 15 minutes later.
- The rule on fixed sources within 2.0 arcsec asks for a depth of 2.5 mag below the source. The data do not reach that for the faint sources.
- One image cannot show that a source moves. A variable source could also pass these rules.
- Known minor planets were not checked, to keep the measurement blind.

## Correction to the first list (R07)
`SECOND.md` says that the part of R07 on the chip was searched. That run used 10 arcsec around a shifted point and so missed part of the region. It was run again with a wider radius. About half of the region is on the chip, and 43% of that half is flagged edge. The highest peak is 2.42 (limit magnitude 23.75). The result stays: nothing accepted. The first files were not changed.
''')

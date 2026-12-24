# Pictures of ten objects

Session `skydex-pics`, 24 December 2026. Nothing was sent to anyone. The work was done by an AI session; no astronomer has checked the objects or the pictures. None of the objects has an official designation that we know of, and any of them may be known to others.

## What was made
- `skydex/assets/`: 26 frames cut from public archive images. 24 by 24 arcsec, North up, East left, 512 by 512 pixels, WebP quality 82, each under 40 KB.
  - A1: six single DECam images on six nights (2017 to 2024). Two of them, 20 February 2021 and 1 June 2021, have an empty partner.
  - A2, A5, A11, A13, A14, A19, A24, A27, A32: one single image and one empty partner each.
- `skydex/frames.json`: image name, station, middle of the exposure (UTC), filter, exposure time, S/N, place, crosshair, checks and notes for each frame.
- `skydex/contact_sheet.png`: all frames with labels.
- `skydex/a1_elements.json`: elements of A1 and their check.
- `skydex/code/`: the programs. `make.py` makes every frame again.

## How
Dark sources on light sky. Grey runs in a straight line from 2 times the noise below the sky (white) to 8 times above it (black), with the noise measured in each image. The same rule holds for every frame. Cubic resampling only; no masking, no other smoothing, no retouching, nothing drawn in. Cosmic rays and detector defects are left in.
The frames are centered on the places in our notes, and S/N values come from there too (the source is named for each frame). Nothing was measured again for a report.

## Checks
- I looked at the contact sheet: every object is visible at the crosshair and no partner shows a source there.
- Simple S/N at the crosshair: 14 to 53 in the object frames, at most 1.7 in the partners.
- Depth: stars near the place, seen in both images, tell how strong the object would be in the partner at the same brightness (color is not corrected). That gives S/N 8 or more in every partner, so an empty partner means something.
- Direction: a Pan-STARRS star near A14 lies where the frame shows it, to the south-west.

## A1 elements
Taken from `results/followup/peak3_final.json` (branch `lead`), the same orbit as in `peak3_final.md` with more digits. With the pull of the planets, they give the 11 measured places with an rms of 0.08 arcsec, the largest miss 0.17.
**As a fixed ellipse without the planets they miss by up to 46 arcsec** (rms 23). The epoch is April 2020. A page that draws the orbit can use them; a page that computes places on the sky needs the planets.

## Weak points
- **A1, 20 February 2021:** a cosmic-ray trail ends about 2 arcsec from the object. It is the strongest A1 image, so it stays; do not mistake the black line for the object.
- **A1, 29 March 2017:** faint, S/N 10.5.
- **A1, 1 April 2024:** the object lies about 0.3 arcsec from the crosshair, because the sky map in the image header is off by that much.
- **A11:** the partner is in g, the object frame in r.
- **A13:** the partner comes from another, less sensitive telescope. A cosmic ray close to the crosshair ruled out the CFHT image of the next night.
- **A14:** taken from the Bok telescope (S/N 16.6). The deeper CFHT images of 2009 have a header sky map that is about 20 arcsec off.
- **A32:** not its strongest images. Those of 2024 (S/N up to 46) are in the NOIRLab archive (astroarchive.noirlab.edu), which did not answer from this machine.
- The simple S/N is mostly higher than the S/N in the notes, which take the noise from planted or blank places. Quote the notes.
- Partners were looked for only in the Legacy Surveys viewer and, for A13, at CADC, not in every archive.

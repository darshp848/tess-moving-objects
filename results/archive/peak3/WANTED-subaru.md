# Subaru HSC images that should show peak 3: exact list

Written 24 December 2026. Nothing here was downloaded. The search page and the headers of SMOKA are open. The image files need a SMOKA account. No account was made.

Peak 3 is a point source of about g 23.2. It moves about 2" per hour here, so it does not trail.
All files are raw frames of one CCD (2144 x 4241 px, 0.168"/px, about 18 MB). Places are ICRS at the middle of the exposure, from `results/archive/peak3_orbit.json`.

## Set 1: 11 January 2018, filter HSC-g, program o17652 (public). Best set: four clean exposures within 8 minutes

| Exposure | Frame to order | CCD | Middle of exposure (UTC) | Exposure (s) | RA (deg) | Dec (deg) | Place on the CCD (x, y)* | Distance to the edge | Expected S/N |
|---|---|---|---|---|---|---|---|---|---|
| HSCE00136500 | HSCA13650055 | 97 | 13:43:30.2 | 120 | 196.699548 | +23.387063 | 1391, 580 | 99" | 25 |
| HSCE00136502 | HSCA13650245 | 92 | 13:46:00.9 | 120 | 196.699552 | +23.387082 | 712, 1505 | 121" | 25 |
| HSCE00136504 | HSCA13650446 | 91 | 13:48:31.3 | 120 | 196.699556 | +23.387101 | 1150, 3257 | 153" | 25 |
| HSCE00136506 | HSCA13650656 | 96 | 13:51:01.7 | 120 | 196.699560 | +23.387121 | 1817, 2312 | 39" | 25 |
| HSCE00136498 | HSCA13649846 | 91 | 13:40:59.3 | 120 | 196.699544 | +23.387044 | near the edge | 3" (may be off) | 25 |
| HSCE00136496 | HSCA13649646 | 91 | 13:39:14.0 | 30 | 196.699540 | +23.387030 | near the edge | 3" (may be off) | 12 |

Error of the predicted place: 0.02". The moon was 25% lit and 13 to 15 degrees up, so the real S/N may be lower.

## Set 2: 5 May 2025, filter HSC-g, program o25146

| Exposure | Frame to order | CCD | Middle of exposure (UTC) | Exposure (s) | RA (deg) | Dec (deg) | Place on the CCD (x, y)* | Distance to the edge | Expected S/N |
|---|---|---|---|---|---|---|---|---|---|
| HSCE00361648 | HSCA36164839 | 86 | 07:18:03.2 | 60 | 204.605442 | +20.314036 | 878, 2580 | 149" | 15 |
| HSCE00361652 | CCD 50; frame number not verified (guess HSCA36165270) | 50 | 07:21:05.6 | 60 | 204.605401 | +20.314040 | 660, 4100 | 13" | 14 |
| HSCE00361656 | none: the place falls between two CCDs | - | 07:24:07.7 | 60 | 204.605360 | +20.314044 | off by 6" | - | - |

Error of the predicted place: 0.05" in RA, 0.04" in Dec.

*x and y in the CCD frame of the LSST software (left and right swapped against the raw file). The frame numbers of set 1 (500 to 506) and of 361648 were checked in the header (DET-ID). The CCD of the two edge exposures is less certain.

## How to get them
- Search: https://smoka.nao.ac.jp/HSCsearch.jsp , mode "Frame", by exposure number.
- Registration: https://smoka.nao.ac.jp/register.jsp . It asks for name, e-mail, affiliation, postal address, phone, position and purpose. The answer comes by e-mail in 1 to 2 working days. Use is non-commercial. Last year the office closed from 27 December to 4 January.
- Order also one bias and one flat set of the same run if raw frames are to be measured; for a position alone the overscan is enough.
- HSCLA2020 (https://hscla.mtk.nao.ac.jp/) may hold set 1 as calibrated images. It wants its own account. Not verified.
- An astronomer who already has a SMOKA account can order these frames directly.

## What the images would give
Four positions in 8 minutes, each good to about 0.02" to 0.03", in January 2018, and one or two in May 2025. This would be a night on a third large telescope with several exposures of the same object.

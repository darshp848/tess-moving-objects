---
id: tess-archive-distant-object-candidates
name: Eleven distant object candidates from TESS and archive images
batch_count: 11
short_description: Eleven candidate faint bodies in the outer solar system, traced by AI in public telescope images
claim: Eleven candidate outer solar system objects from an AI-run shift-and-stack search of TESS images, each measured in single archive images from the ground (180 positions, 2000 to 2025). For each, one orbit fits all positions. No identification was found in the sources checked on 2026-12-25, and no astronomer has reviewed them.
claim_type: candidate
status: candidate
kind: trans-neptunian-object-candidates
uat:
- Trans-Neptunian objects
- Centaur group
- Kuiper belt
moving: true
discoverer: D. Patel (@darshp848), with Claude (Anthropic) and GPT (OpenAI)
github:
- darshp848
orcid: 0009-0003-3137-8428
discovered_date: '2026-12-24'
viewer: solar-orbit
images:
  cutouts:
  - src: findings/assets/tess-archive-distant-object-candidates/a19_20180312.webp
    label: A19 · Dark Energy Camera 2018-03-12 r · S/N 21
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a19_20180312_empty.webp
    label: A19 · Dark Energy Camera 2019-01-29 r · same place on another night, nothing there
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a2_20181013.webp
    label: A2 · Dark Energy Camera 2018-10-13 r · S/N 14
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a5_20200317.webp
    label: A5 · Dark Energy Camera 2020-03-17 r · S/N 19
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a11_20181103.webp
    label: A11 · Dark Energy Camera 2018-11-03 r · S/N 15
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a13_20171123.webp
    label: A13 · CFHT 2017-11-23 r · S/N 48 · the small sharp black dots are flaws of the detector or cosmic rays
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a14_20181214.webp
    label: A14 · Bok telescope 2018-12-14 r · S/N 20
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a24_20230717.webp
    label: A24 · Dark Energy Camera 2023-07-17 r · S/N 16 · the striped band is a flaw of the detector
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a32_20210301.webp
    label: A32 · Dark Energy Camera 2021-03-01 i · S/N 23
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a35_20230717.webp
    label: A35 · Dark Energy Camera 2023-07-17 r · S/N 13
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/tess-archive-distant-object-candidates/a36_20170721.webp
    label: A36 · Dark Energy Camera 2017-07-21 g · S/N 19
    crosshair:
    - 0.5
    - 0.5
  fov_arcsec: 24
  scale_label: 24 arcsec wide, North up, East left
coords:
  ra_deg: 149.0639036
  dec_deg: -22.1226643
  epoch_mjd: 59240.2316
identifiers:
- TMOA02 (report to the Minor Planet Center), A2 (project repository)
- TMOA05 (report to the Minor Planet Center), A5 (project repository)
- TMOA11 (report to the Minor Planet Center), A11 (project repository)
- TMOA13 (report to the Minor Planet Center), A13 (project repository)
- TMOA14 (report to the Minor Planet Center), A14 (project repository)
- TMOA19 (report to the Minor Planet Center), A19 (project repository)
- TMOA24 (report to the Minor Planet Center), A24 (project repository)
- TMOA27 (report to the Minor Planet Center), A27 (project repository)
- TMOA32 (report to the Minor Planet Center), A32 (project repository)
- TMOA35 (report to the Minor Planet Center), A35 (project repository)
- TMOA36 (report to the Minor Planet Center), A36 (project repository)
summary_rows:
- label: objects
  value: eleven, two of them Centaurs
  dim: candidates
- label: positions
  value: 180 single-image positions
  dim: 2000 to 2025; each measured twice
- label: most tilted orbit
  value: 'A19: i = 108.2 deg, a = 265 au'
  dim: 14 positions, 11 nights
- label: review
  value: no astronomer has checked this
  dim: each position measured by two AI sessions
viewer_data:
  export_pill: 'Eleven candidates · orbit shown: A19'
  orbits_file: findings/code/tess-archive-distant-object-candidates/catalog.csv
  el:
    a: 264.85265
    e: 0.9241422
    i: 108.22354
    node: 350.130498
    peri: 260.70238
    M0: 359.027048
    n: 0.0002286639
    epoch: 2458508.5
  obs_jd:
  - 2456385.688375
  - 2456721.5595
  - 2457091.685262
  - 2457091.685946
  - 2458189.769102
  - 2458189.770469
  - 2458509.839878
  - 2458511.664518
  - 2458512.618192
  - 2458512.618872
  - 2458530.606799
  - 2458641.464494
  - 2458880.858358
  - 2459240.7316
reproduce:
  command: null
  files:
  - path: findings/code/tess-archive-distant-object-candidates/catalog.csv
    label: Orbits, numbers of positions and dates
  - path: findings/code/tess-archive-distant-object-candidates/TMOA02.psv
    label: Positions of TMOA02, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA05.psv
    label: Positions of TMOA05, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA11.psv
    label: Positions of TMOA11, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA13.psv
    label: Positions of TMOA13, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA14.psv
    label: Positions of TMOA14, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA19.psv
    label: Positions of TMOA19, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA24.psv
    label: Positions of TMOA24, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA27.psv
    label: Positions of TMOA27, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA32.psv
    label: Positions of TMOA32, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA35.psv
    label: Positions of TMOA35, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA36.psv
    label: Positions of TMOA36, as sent to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA19_added.psv
    label: Added positions of TMOA19, not yet submitted to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA24_added.psv
    label: Added positions of TMOA24, not yet submitted to the Minor Planet Center (ADES format)
  - path: findings/code/tess-archive-distant-object-candidates/TMOA32_added.psv
    label: Added positions of TMOA32, not yet submitted to the Minor Planet Center (ADES format)
  repo: https://github.com/darshp848/tess-moving-objects
  data_inputs: Public TESS full-frame images (MAST) and public archive images (NOIRLab, CADC, Legacy Surveys, SDSS, Pan-STARRS, ESO); image and program numbers are in the position files
credit:
  observed_by: TESS (NASA/MIT) and the teams of the ground programs named in the position files
  measured_by: Claude (Anthropic) models and, separately, GPT-6.3 Astra (OpenAI), directed by D. Patel
  found_by: Claude (Anthropic) models, directed by D. Patel, a student at Texas A&M University
data:
  survey: TESS full-frame images, public ground archives, Gaia DR3, Pan-STARRS DR2
  release: public archive data
  usage_rules: public
known_check:
  date: '2026-12-25'
  sources:
  - Minor Planet Center orbit file, daily update and isolated tracklet file
  - Minor Planet Center positions of unnumbered objects and comets, compared at their own dates
  - JPL Small-Body Database
  - IMCCE SkyBoT
  - SkyDex entries and tables
  - OrbitSift, arXiv 2611.14330v6
  result: No identification found. Withheld lists and the newest circulars could not be checked, and SkyBoT gave no answer for one night of A24. A35 lies in images of another search for distant objects; we found no public list of all its finds. Other teams searched images that hold A36, or a catalog made from them, for distant objects; what they have not published could not be compared.
reported_to: 'Minor Planet Center, one submission per object (the IDs start with date and time): TMOA02 2026-12-24T23:01:29.044_0000CRuX; TMOA05 2026-12-24T23:01:30.140_0000CRuY; TMOA11 2026-12-25T00:50:11.699_0000CRvQ; TMOA13 2026-12-24T23:04:15.842_0000CRue; TMOA14 2026-12-25T01:39:15.258_0000CRvn; TMOA19 2026-12-24T23:01:32.432_0000CRua; TMOA24 2026-12-24T23:01:33.606_0000CRub; TMOA27 2026-12-24T23:01:34.746_0000CRuc; TMOA32 2026-12-24T23:01:35.895_0000CRud; TMOA35 2026-12-25T05:17:01.175_0000CRwj; TMOA36 2026-12-25T07:48:50.529_0000CRxh; review requested (MPCHLP-7734), pending. The 10 positions added on 25 December 2026 (TMOA19, TMOA24, TMOA32) have not been submitted; the Center has been asked how it wants them'
---

## Plain-language summary
AI models added up public images from the TESS satellite along possible paths and found faint, slow signals that could be objects in the outer solar system. Eleven of them also show up in single images from telescopes on the ground, on several nights over about two years or more.

## Introduction
TESS watches one part of the sky for weeks, so an object too faint for one image can show up when many are added along its motion. The search aimed at Centaurs, which move between Jupiter and Neptune, and at objects farther out. An earlier result is [TMO0003](https://skydex.org/tmo0003-tess-decam-tno-candidate).

## Methods
Stars were removed from the TESS images, which were then shifted and added along many possible orbits. The same search with the motion reversed measured false alarms. The orbits led to archive images from the ground. Two AI systems (Claude and GPT) measured these separately, except eight images of A32 that two GPT sessions measured. Ten positions were added later (six of A19, two each of A24 and A32); two Claude sessions measured these, the second without knowing which of its places were real, and GPT then measured all ten as well. A35 and A36 came last: two Claude programs measured each, and GPT then measured all 11 images of A35 and all 11 of A36. Only positions that both sessions accept are listed; the two agree within 0.12 arcsec on each axis.

## Results
One orbit fits all positions of each object. a is the size of the orbit and q the closest distance to the Sun, both in au.

| Object | a | e | i (deg) | q | Positions, nights | Years |
|---|---|---|---|---|---|---|
| A2 | 33.4 | 0.37 | 38.7 | 21.2 | 15 on 13 | 2009 to 2024 |
| A5 | 47.5 | 0.06 | 30.9 | 44.5 | 13 on 8 | 2016 to 2023 |
| A11 | 54.2 | 0.35 | 16.9 | 35.0 | 14 on 10 | 2010 to 2018 |
| A13 | 69.8 | 0.54 | 19.1 | 32.0 | 10 on 7 | 2015 to 2017 |
| A14 | 26.9 | 0.45 | 24.9 | 14.9 | 29 on 11 | 2009 to 2021 |
| A19 | 265 | 0.92 | 108.2 | 20.1 | 14 on 11 | 2013 to 2021 |
| A24 | 22.2 | 0.33 | 30.1 | 14.9 | 30 on 18 | 2014 to 2024 |
| A27 | 66.2 | 0.47 | 22.7 | 35.2 | 17 on 10 | 2015 to 2020 |
| A32 | 53.3 | 0.63 | 24.7 | 19.8 | 16 on 12 | 2005 to 2025 |
| A35 | 44.0 | 0.37 | 19.4 | 27.6 | 11 on 10 | 2016 to 2024 |
| A36 | 41.3 | 0.09 | 31.1 | 37.6 | 11 on 8 | 2000 to 2024 |

A19 stands out: its orbit is tilted by 108 degrees, so, if the orbit is right, it goes around the Sun against the direction of the planets.

## Discussion
No astronomer has checked this, and any of these objects may already be known under a name we did not find. This matters most for A11, A35 and A36: other teams took or searched images that hold them to find distant objects, so those teams may already have them. Most nights have a single image, and both AI systems used the same images and star catalog. Main doubts:

- A2: faint in five of its 15 images
- A5: the first night was reduced from raw data by our own program, and its time could not be tested
- A11: most nights have one image, those of 2010 and 2011 are faint (S/N 6 and 7) and show it brighter than expected, as happens when noise helps, and the two images of 2012 come from another team's survey for distant objects, which may have seen it before
- A13: only two years, and a weak first night
- A14: the positions of 2012, 2013 and 2021, which tie its nights together, are faint (S/N 5 to 7), and one more faint image, from 2020, does not fit well and was left out; a later sum of 77 other Pan-STARRS images of 2010 to 2015 shows a source at the same place (S/N 14, none of 1,000 decoys as high), but some of these images had been looked at before
- A19: four of its five added nights (2013 to 2021) have a single faint position, found near a predicted place; five clearer images of March 2014 were left out because the archive flags the pixels; one telescope
- A24: one image on 11 of 18 nights; one of the two added images of 2024 lies 0.23 arcsec (2.3 sigma) off the earlier orbit
- A27: three images carry two start times, 3 seconds apart (an effect of 0.002 arcsec)
- A32: eight of its first 14 images were measured by two GPT sessions, none by Claude; the two added images of 2005 come from one night, 14 years before all others
- A35: its clearest image, of 1 September 2016, comes from another team's search for distant objects (program 2016B-0288), so that team may already have it; we found no published record. The two VST images are faint (S/N 5 to 7), it looks somewhat blurred in one image of 2024, and six weaker positions were left out
- A36: other teams searched some of its images (the DECaLS survey), or a catalog made from such images, for distant objects and may already have it; we found no published record. Its 24-year span rests on faint Sloan images of 2000 and 2001 (S/N 7 to 8) and one CFHT image of 2001; without the two Sloan images of 2000 it would narrowly miss one of our rules. TESS shows it in one sector only: a test in a second one did not confirm it. Two weaker positions were left out

The best next test is a fresh image of each object. Code, failed tests, weaker candidates and corrections are in the linked repository.

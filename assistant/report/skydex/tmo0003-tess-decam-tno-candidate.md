---
id: tmo0003-tess-decam-tno-candidate
name: TMO0003
short_description: Candidate object 42 times as far from the Sun as Earth, traced by AI in public telescope images
claim: 'Candidate trans-Neptunian object from an AI-run shift-and-stack search of TESS images (Sector 23, S/N 10.2), measured in 11 single Dark Energy Camera images on 8 nights from 2017 to 2024. One orbit fits all 11 positions with an rms of 0.06 arcsec: a = 45.69 AU, e = 0.164, i = 27.88 deg. No identification was found in the sources checked on 2026-12-24, and no astronomer has reviewed it.'
claim_type: candidate
status: candidate
kind: trans-neptunian-object-candidate
uat:
- Trans-Neptunian objects
- Kuiper belt
moving: true
discoverer: D. Patel (@darshp848), with Claude (Anthropic) and GPT (OpenAI)
github:
- darshp848
orcid: 0009-0003-3137-8428
discovered_date: '2026-12-24'
viewer: solar-orbit
images:
  crosshair: false
  cutouts:
  - src: findings/assets/tmo0003-tess-decam-tno-candidate/2017-03-16_object.webp
    label: Dark Energy Camera 2017-03-16 z · S/N 14
  - src: findings/assets/tmo0003-tess-decam-tno-candidate/2017-03-16_empty.webp
    label: 'Dark Energy Camera 2017-03-16 place in 8 images of other nights: nothing there'
  - src: findings/assets/tmo0003-tess-decam-tno-candidate/2018-02-14_object.webp
    label: Dark Energy Camera 2018-02-14 r · S/N 15
  - src: findings/assets/tmo0003-tess-decam-tno-candidate/2018-02-14_empty.webp
    label: 'Dark Energy Camera 2018-02-14 place in 8 images of other nights: nothing there'
  - src: findings/assets/tmo0003-tess-decam-tno-candidate/2021-02-20_object.webp
    label: Dark Energy Camera 2021-02-20 i · S/N 20 · the bright line is not part of the object
  - src: findings/assets/tmo0003-tess-decam-tno-candidate/2021-06-01_object.webp
    label: Dark Energy Camera 2021-06-01 i · S/N 16
  fov_arcsec: 11.6
  scale_label: 11.6 arcsec wide, North up, East left
coords:
  ra_deg: 203.9334246
  dec_deg: 20.7709538
  epoch_mjd: 60401.178543
identifiers:
- TMO0003 (name used in the report to the Minor Planet Center)
- A1, peak 3, signal 3 (names in the project repository)
summary_rows:
- label: orbit
  value: a = 45.69 AU, e = 0.164, i = 27.88 deg
  dim: closest to the Sun 38.2 AU; 42.2 AU away in 2020
- label: positions
  value: 11 single images, 8 nights
  dim: 2017-03-16 to 2024-04-01; rms 0.06 arcsec
- label: brightness
  value: r = 22.3 to 22.5
  dim: Pan-STARRS system
- label: review
  value: no astronomer has checked this
  dim: measured by two separate codes, both written by AI
viewer_data:
  export_pill: TMO0003 · candidate · a = 45.69 AU · i = 27.88 deg
  el:
    a: 45.6869
    e: 0.16362
    i: 27.87784
    node: 98.645
    peri: 159.58
    M0: 306.243
    n: 0.00319166
    epoch: 2458941.25
  obs_jd:
  - 2457828.792284
  - 2457841.716727
  - 2457841.717947
  - 2457895.563275
  - 2458163.836538
  - 2458191.768693
  - 2458191.77021
  - 2459265.87701
  - 2459366.544362
  - 2459366.546906
  - 2460401.678543
reproduce:
  command: null
  files:
  - path: findings/code/tmo0003-tess-decam-tno-candidate/TMO0003_W84.psv
    label: The 11 positions, as sent to the Minor Planet Center (ADES format)
  repo: https://github.com/darshp848/tess-moving-objects
  data_inputs: Public TESS full-frame images (MAST) and public Dark Energy Camera images (NOIRLab Astro Data Archive, Legacy Surveys); program and exposure numbers are in the position file
credit:
  observed_by: TESS (NASA/MIT); Dark Energy Camera programs 2014B-0404, 2021A-0149 and 2019A-0305
  measured_by: Claude (Anthropic) models, with some reviews by GPT (OpenAI), directed by D. Patel
  found_by: Claude (Anthropic) models, directed by D. Patel, a student at Texas A&M University
data:
  survey: TESS full-frame images, Dark Energy Camera archive, Gaia DR3, Pan-STARRS DR2
  release: public archive data
  usage_rules: public
known_check:
  date: '2026-12-24'
  sources:
  - Minor Planet Center orbit file and isolated tracklet file
  - JPL Small-Body Database
  - IMCCE SkyBoT
  - orbits in SkyDex entries (commit 7f01708)
  - OrbitSift, arXiv 2611.14330v6
  - Han et al. 2026, arXiv 2611.18452
  result: No identification found. Withheld lists and the newest circulars could not be checked.
reported_to: Minor Planet Center, 2026-12-24, submission 2026-12-24T15:36:36.437_0000CRqb; review requested, pending
---

## Plain-language summary
AI models added up public images from the TESS satellite along possible paths and found a faint, slow object about 42 times as far from the Sun as Earth. They then found it again in eleven single images from a telescope in Chile, taken over seven years.

## Introduction
TESS watches the same part of the sky for weeks, so an object too faint for one image can show up when many are added along its motion. This is one result of a search for distant objects that was run by AI models and directed by a student.

## Methods
The TESS images were cleaned of stars, shifted and added along many possible orbits; the same search with the motion reversed measured false alarms. The orbit from TESS led to archive images of the Dark Energy Camera, where two separate codes, both written by AI models, measured each position against Gaia DR3 stars. In images of other nights, the same places are empty.

## Results
The two codes agree to 0.03 arcsec, and one orbit fits all 11 positions: a = 45.687 au, e = 0.1636, i = 27.878 deg, closest distance to the Sun 38.2 au. Leaving out each night in turn moves its predicted place by at most 0.24 arcsec. The object has r = 22.3 to 22.5. The same orbit leads to sources in older archive images of 2004 to 2014 and in later ones up to 2026; those are not part of this entry's positions.

## Discussion
No astronomer has checked this, and it may already be known under a name we did not find. Five of the eight nights have a single image, it cannot be proven that all rules were written before looking, and a second TESS signal (Sector 50, S/N 6.7) is below our own limit of 7.5. One image of June 2025 shows only a weak source at the predicted place (S/N 4.7). The best next test is a fresh image. All code, failed tests and corrections are in the linked repository.

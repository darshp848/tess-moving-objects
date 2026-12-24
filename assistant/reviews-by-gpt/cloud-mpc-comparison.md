# Two separate measurements of nine objects, compared

24 December 2026. Made by `cmp_astra.py` in this folder. "Ours" are the positions of the branches `mpc-1`, `mpc-2` and `mpc-3` (Claude models). "Astra" is GPT-6.3 Astra. No astronomer has checked either.

**Both accept 123 positions. Their places differ by at most 0.078 arcsec per axis.** They use the same images and the same star catalog, so an error in those would be shared. The limit, set before: 0.1 arcsec per axis, or 2 sigma of both errors together.

```
A2: ours 21, Astra 16, BOTH 15 on 13 dates | mean shift +0.002 +0.011, largest 0.057 arcsec, largest time gap 0.364 s, station codes [('645', '645'), ('F51', 'F51'), ('W84', 'W84')]
   only ours: ['SDSS run 8116 camcol 3 field 35 ba S/N 13.8', 'SDSS run 8116 camcol 3 field 35 ba S/N 10.9', 'SDSS run 8142 camcol 1 field 33 ba S/N 9.5', 'SDSS run 8142 camcol 1 field 33 ba S/N 5.1', '1924.043.wrp.r.55424_42331 S/N 5.0', '1927.024.wrp.r.56571_26616 S/N 5.4']
   only Astra: ['c4d_180902_061924 2018-09-02 S/N 14.32']

A5: ours 14, Astra 15, BOTH 13 on 8 dates | mean shift +0.003 +0.002, largest 0.063 arcsec, largest time gap 0.000 s, station codes [('W84', 'W84')]
   only ours: ['c4d_200131_040201 S/N 6.5']
   only Astra: ['c4d_150308_025451 2015-03-08 S/N 14.2', 'c4d_150308_025752 2015-03-08 S/N 14.2']

A11: ours 7, Astra 5, BOTH 5 on 4 dates | mean shift -0.002 -0.016, largest 0.060 arcsec, largest time gap 0.001 s, station codes [('W84', 'W84')]
   only ours: ['c4d_181103_040710 S/N 14.1', 'c4d_181103_041058 S/N 15.8']

A13: ours 10, Astra 12, BOTH 10 on 7 dates | mean shift +0.000 +0.005, largest 0.075 arcsec, largest time gap 0.001 s, station codes [('695', 'U90'), ('T14', 'T14'), ('V00', 'V00')]
   only Astra: ['k4m_160126_063207 2016-01-26 S/N 8.72', 'ksb_170320_025939 2017-03-20 S/N 9.51']

A14: ours 21, Astra 22, BOTH 21 on 5 dates | mean shift +0.015 +0.042, largest 0.078 arcsec, largest time gap 0.008 s, station codes [('T14', 'T14'), ('V00', 'V00')]
   only Astra: ['g96_20210114_2b_n47037_01_00 2021-01-14 S/N 5.82']

A19: ours 8, Astra 8, BOTH 8 on 6 dates | mean shift -0.002 +0.003, largest 0.024 arcsec, largest time gap 0.000 s, station codes [('W84', 'W84')]

A24: ours 29, Astra 31, BOTH 28 on 17 dates | mean shift -0.002 -0.001, largest 0.038 arcsec, largest time gap 0.000 s, station codes [('W84', 'W84')]
   only ours: ['c4d_170926_235846 S/N 6.9']
   only Astra: ['c4d_140718_040717 2014-07-18 S/N 5.46', 'c4d_170924_000548 2017-09-24 S/N 7.39', 'c4d_220702_084144 2022-07-02 S/N 6.28']

A27: ours 18, Astra 22, BOTH 17 on 10 dates | mean shift -0.001 +0.006, largest 0.018 arcsec, largest time gap 0.000 s, station codes [('T14', '568'), ('W84', 'W84')]
   Astra measured but withheld: ['c4d_180903_091430 d -0.007 -0.009']
   only Astra: ['c4d_161002_043951_ooi_r_v1 2016-10-02 S/N 26.4', 'c4d_161002_044153_ooi_i_v1 2016-10-02 S/N 25.3', 'c4d_161002_044353_ooi_g_v1 2016-10-02 S/N 19.8', 'c4d_180812_052758_ooi_g_v1 2018-08-12 S/N 17.7', 'c4d_201122_003201_ooi_i_v1 2020-11-22 S/N 10.4']

A32: ours 6, Astra 14, BOTH 6 on 5 dates | mean shift -0.001 -0.001, largest 0.007 arcsec, largest time gap 0.000 s, station codes [('W84', 'W84')]
   only Astra: ['c4d_210226_052633_ooi_i_v1 2021-02-26 S/N 9.5', 'c4d_220510_234259_ooi_i_v1 2022-05-10 S/N 11.8', 'c4d_240212_063128_ooi_g_v1 2024-02-12 S/N 27.2', 'c4d_240217_064635_ooi_r_v1 2024-02-17 S/N 43.8', 'c4d_250417_090349_ooi_i_v1 2025-04-17 S/N 8.3', 'c4d_250418_084020_ooi_r_v1 2025-04-18 S/N 15.4', 'c4d_250418_090310_ooi_i_v1 2025-04-18 S/N 17.1', 'c4d_250418_091547_ooi_z_v1 2025-04-18 S/N 12.6']

positions accepted by both: 123
```

Station of the Mayall telescope: the Center's list has a code of its own for it, U90. Our drafts said 695 (Kitt Peak); U90 will be used. For the Canada-France-Hawaii Telescope we use T14; Astra used 568 for A27.

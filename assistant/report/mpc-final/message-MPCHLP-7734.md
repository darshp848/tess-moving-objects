Sent to the help desk of the Minor Planet Center on 24 December 2026 at 23:39 UTC, reference MPCHLP-7734. The contact lines are left out here.

Subject: Archival positions of seven distant object candidates (02, 05, 13, 19, 24, 27, 32), one submission each

Hello,

I submitted 105 archival positions of seven objects that I could not match to any known object, one file per object. I am not yet a verified submitter of archival observations; this adds to my request MPCHLP-7722 of 24 December (TMO0003). I know that seven objects are a lot to review, and there is no hurry. Up to two more objects may follow after a further check.

Why they may matter: the fitted orbit of TMOA19 is retrograde (i 108 deg) and large (a 265 au, q 20 au). If you can only look at one, please take this one. TMOA24 has the orbit of a Centaur. TMOA13, TMOA27 and TMOA32 have orbits larger than 50 au. The positions cover 1.9 to 15 years.

TMOA02  submission 2026-12-24T23:01:29.044_0000CRuX
   a 33.4 au, e 0.366, i 38.7 deg, q 21.2 au; 15 positions on 13 nights, 2009-10-18 to 2024-11-09; stations 645 F51 W84; rms 0.07 arcsec
   main doubt: five of the 15 images are faint (S/N 5.4 to 6.4), all of them Pan-STARRS warps
TMOA05  submission 2026-12-24T23:01:30.140_0000CRuY
   a 47.5 au, e 0.064, i 30.9 deg, q 44.5 au; 13 positions on 8 nights, 2016-03-03 to 2023-01-28; stations W84; rms 0.06 arcsec
   main doubt: the first night (2016 March 3) was reduced from raw data with a program made for this project, has no asteroid check of its time, and a star lies 4 arcsec away
TMOA13  submission 2026-12-24T23:04:15.842_0000CRue
   a 69.8 au, e 0.541, i 19.1 deg, q 32.0 au; 10 positions on 7 nights, 2015-11-24 to 2017-11-24; stations 695 T14 U90; rms 0.05 arcsec
   main doubt: arc of two years; one weak image (S/N 6) on the first night; asteroids hint at a clock error of about 13 s in one Mayall image (under 0.01 arcsec)
TMOA19  submission 2026-12-24T23:01:32.432_0000CRua
   a 264.8 au, e 0.924, i 108.2 deg, q 20.1 au; 8 positions on 6 nights, 2018-03-12 to 2020-02-01; stations W84; rms 0.04 arcsec
   main doubt: the size of the orbit depends on the first and last nights (a is good to about 1 au, the formal error is 0.24); two more images of the first night were left out at a chip edge; one telescope, 1.9 years
TMOA24  submission 2026-12-24T23:01:33.606_0000CRub
   a 22.2 au, e 0.331, i 30.1 deg, q 14.9 au; 28 positions on 17 nights, 2014-07-18 to 2023-07-31; stations W84; rms 0.06 arcsec
   main doubt: 11 of 17 nights have one image; asteroids tested the time on 4 of the 17 nights
TMOA27  submission 2026-12-24T23:01:34.746_0000CRuc
   a 66.2 au, e 0.468, i 22.7 deg, q 35.2 au; 17 positions on 10 nights, 2015-12-27 to 2020-11-22; stations T14 W84; rms 0.03 arcsec
   main doubt: the shutter times of the three CFHT images differ by 3 seconds between two header fields (0.002 arcsec)
TMOA32  submission 2026-12-24T23:01:35.895_0000CRud
   a 53.3 au, e 0.629, i 24.7 deg, q 19.8 au; 14 positions on 11 nights, 2019-01-29 to 2025-04-18; stations W84; rms 0.04 arcsec
   main doubt: eight of the 14 images were measured by two GPT sessions, none by Claude

Checks so far: two AI systems (Claude and GPT) measured the images separately against Gaia DR3, with the exception named for TMOA32. Only positions that both accept are in the files, and they agree within 0.08 arcsec on each axis. Images of other nights show nothing at these places. One orbit fits all positions of each object in two separate orbit programs. For every object, known asteroids in at least one of the images were used to check time and position. Times are mid-exposure in UTC; the Pan-STARRS warp times were changed from TAI to UTC. I found no match in MPCORB, the Isolated Tracklet File, the JPL small-body service, SkyBoT (no answer for one night of TMOA24), the positions released with arXiv 2611.14330v6 or the public SkyDex lists on 24 December 2026.

One question about the station code: the Bok 2.3m images of TMOA13 are older than the start date of V00 (2019 August 12), and V00 was refused. I used 695 (Kitt Peak) for them and named the telescope in the file. Please tell me if you want another code.

Two things you should know. Most nights have only one position, because these are archive images. The search, the measurements and the checks were done with AI tools under my direction. I am a student at Texas A&M University, not a professional astronomer, and no astronomer has reviewed this yet.

All code, measurements, checks and corrections are in a public repository on my GitHub: https://github.com/darshp848/tess-moving-objects
The objects are called A2, A5, A13, A19, A24, A27, A32 there. I can also send image cutouts.

Thank you,
D. Patel

---
Follow-up to the same request, sent on 25 December 2026 at 00:51 UTC:

One more object for this request, as announced: TMOA11, submission 2026-12-25T00:50:11.699_0000CRvQ.

a 54.2 au, e 0.354, i 16.9 deg, q 35.0 au; 14 positions on 10 nights, 2010-10-06 to 2018-11-04; stations F51, 809, T14, W84; rms 0.05 arcsec.

Main doubts:
- Seven of the 10 nights have one position. The two oldest images are faint (Pan-STARRS 2010, S/N 5.7; ESO 2.2m 2011, S/N 7.2) and show the object brighter than the CFHT images predict. The orbit does not depend on them.
- The two CFHT images of 28 January and 15 February 2012 belong to program 11BF25, a survey for distant objects. I found no listed object and no isolated tracklet that matches, but that team may have seen this object before me.
- For these two images the header gives no shutter times. I used the start time plus half the exposure; the true middle may be a few seconds later (under 0.01 arcsec).

It was held back earlier today because the 2014 night was not well tied to 2018. The images of 2010, 2011, 2012 and 2017 now tie them. As with the others, the search, the measurements and the checks were done with AI tools under my direction, and no astronomer has reviewed them.

---
Second follow-up, sent on 25 December 2026 at 01:40 UTC:

The second and last of the objects announced for this request: TMOA14, submission 2026-12-25T01:39:15.258_0000CRvn.

a 26.9 au, e 0.446, i 24.9 deg, q 14.9 au (the orbit of a Centaur); 29 positions on 11 nights, 2009-12-13 to 2021-01-18; stations T14, F51, 695, I41, G96; rms 0.05 arcsec.

Main doubts:
- The clear images are those of 2009 (CFHT, 18 positions on two nights) and 2018 (Bok, three nights). They are tied together by two sets of faint single images: Pan-STARRS 2012 and 2013 (S/N 5 to 6.6), and ZTF and Mt. Lemmon in January 2021. Without either set the link would be weak.
- For that reason I held the object back until a separate test was done: the light of 77 other Pan-STARRS images of 2010 to 2015, added up along the orbits that 2009 and 2018 allow. It shows a source at the same place and of the expected brightness (S/N about 14; none of 1,000 decoy tracks came close). Some of these images had been looked at before.
- One more faint image, CFHT 2020 December 17, does not fit well (4 sigma) and is not in the file.
- Seven of the 11 nights have one position.

As for TMOA13, the Bok 2.3m images are older than the start date of V00, so I used 695 and named the telescope in the file. I found no match with a listed object or an isolated tracklet. As with the others, the search, the measurements and the checks were done with AI tools under my direction, and no astronomer has reviewed them.

---
A question, sent on 25 December 2026 at 02:32 UTC:

A question about three objects of this request. After I had submitted them, ten more archival positions of the same objects were found. I have not submitted them, because your page "Reporting Observations" says that one temporary designation may cover several nights only if they are reported in the same message.

TMOA19: 6 more positions on 5 nights, 2013-04-03 to 2021-01-26, station W84. The arc grows from 1.9 to 7.8 years. The orbit does not change: a 264.9 au, e 0.924, i 108.2 deg, q 20.1 au.
TMOA32: 2 more positions on one night, 2005-04-15, station T14. The arc grows from 6 to 20 years.
TMOA24: 2 more positions on one night, 2024-08-24, station W84.

How would you like to receive them?
1. As a new submission with the old temporary designation,
2. as a new submission with a new designation, together with a note that says which objects they belong to,
3. or not at all, until the first positions have been looked at?

Main doubts: four of the five added nights of TMOA19 have a single faint position, found near a predicted place. One of the two TMOA24 positions lies 0.23 arcsec (2.3 sigma) from the earlier orbit. As with the others, the search, the measurements and the checks were done with AI tools under my direction, and no astronomer has reviewed them.

---
A note about A35, sent on 25 December 2026 at 05:17 UTC:

TMOA35, submission 2026-12-25T05:17:01.175_0000CRwj: 11 positions on 10 nights, 2016-09-01 to 2024-09-04, stations W84 and X11. One orbit fits all of them: a 43.98 au, e 0.373, i 19.4 deg, q 27.6 au (chi-square 7.2 for 16 degrees of freedom).

Please note:
- The image of 2016-09-01 comes from program 2016B-0288, a search for distant objects. The object also lies in that program's images of 2 and 5 September 2016. Its team may already have it. I found no published record, and I have not asked them.
- The two X11 positions are faint (S/N 5 to 7), and 9 of the 10 nights have a single position.
- Six weaker positions (2013 to 2023) are not in the file. They agree with the orbit.
- 2025 VE39 is close by in August 2024 (232 arcsec), but one orbit does not fit both objects.

As with the others, the search, the measurements and the checks were done with AI tools under my direction, and no astronomer has reviewed them.

---
A note about A36, sent on 25 December 2026 at 07:48 UTC:

TMOA36, submission 2026-12-25T07:48:50.529_0000CRxh: 11 positions on 8 nights, 2000-09-03 to 2024-08-26, stations 645, T14 and W84. One orbit fits all of them: a 41.35 au, e 0.089, i 31.1 deg, q 37.6 au (chi-square 13.1 for 16 degrees of freedom).

Please note:
- Six of the 11 positions come from DECaLS images (program 2014B-0404). Other teams searched DECaLS images, or a public catalogue made from such images, for distant objects. They may already have this one. I found no published record, and I have not asked them.
- The three positions from the Sloan survey (2000 and 2001) are faint (S/N about 7 to 8). Together with one CFHT image of 2001 they make the arc 24 years long. Without them it is 8 years, and that shorter orbit leads to the same places within 1.5 arcsec, less than its error.
- 5 of the 8 nights have a single position.
- The asteroid (363977) was 73 arcsec away in the CFHT image. It is a separate source there.
- Two weaker positions (19 September 2001 and 29 October 2015) are not in the file. They agree with the orbit.

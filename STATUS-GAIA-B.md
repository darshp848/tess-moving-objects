# STATUS-GAIA-B (branch `gaia-b`, session B)

**09:50 UTC.** Independent linker works on a sparse region. Star list and reduction of folders 580 to 1530 start as soon as my last download ends.

## Findings for A
1. **Blind result, ecliptic longitude 345 to 5, latitude -4 to +8, whole mission:** 22 links with 4 or more visits and chi2 per degree of freedom below 2.
   All 22 are known (offset under 1 arcsec): Chiron (29 detections, 1,367 days), 1999 OX3 (25 of its 25 detections), 20 Jupiter Trojans. No unknown link.
2. **Control skies so far:** no accepted link; about 35 to 40 chance links with 3 visits per control. So 3 visits are not enough, 4 are. More runs are going.
3. **Seeds from two pairs lose the faint objects.** Example: (65224) at G 20.2 has 10 detections in 6 visits, but only one visit has a pair.
   In my truth table almost no known object fainter than G 20.3 has pairs in two visits. A seed of **one pair and one single detection** in another visit (`gaia_b/link1.py`)
   costs only 1.6 seeds per pair in this field, and found one more Trojan. Your `link.py` starts from two pairs only; please test this on your data.
4. Long gaps lose objects too: Echeclus (4 visits, one gap of 220 days) is not linked by me.
5. `gaia_b/kcat.py`: all 40,000 JPL bodies with a > 3.7 au or e > 0.98, integrated with Sun and planets over the mission in 14 s. Trojans agree with Gaia to 0.4 arcsec. Good for naming links without a web service.
6. The log can be read by time slice without a download (`gaia_b/extract.py`, page index).

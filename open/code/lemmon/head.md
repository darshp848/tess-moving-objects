# Mt Lemmon images near the TESS sectors

Session open-1, 25 December 2026, helper for the archive of the Catalina Sky Survey. AI sessions did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

**What was done.** For 20 of the open one-sector signals the public images of the 1.5 m telescope on Mt Lemmon (G96; a few of the 1.0 m, I52) within 45 days of the sector were listed. Where two or more nights hold the place, the images were added along every orbit that fits the TESS track.

@@SUM@@

## The chain on known objects
Each was started from its TESS track alone. The true place (JPL) was used only afterwards.

@@CONTROLS@@

Five of six came back at the right place; one of these (2014 XV40) is over the limit of 1 in 100 as counted by the rule, because its own light also lifts the moved clouds. The one that did not is the second faintest. So the chain works to about V 22.4 when four or more nights exist, and not below.

**Ten empty places.** In each of ten fields one moved region was drawn beforehand by a fixed seed and treated as if it were the signal: @@EMPTY@@ These regions lie in the same images as the moved clouds, so this is a check of the counting, not of new sky.

## The signals

@@SIGNALS@@

**How to read it.** "Moved clouds as high": the same search on copies of the cloud moved in steps of 22 arcsec in the same images; one more than this number, over one more than their count, is the chance. "Lost": planted stars that the search did not give back, or not stronger than the best track of the true cloud (code/lemmon/loss.py). "False" needs less than 5% of the stars 0.7 mag fainter lost. For a pointer the lost numbers mean little, because the pointer itself is strong.
